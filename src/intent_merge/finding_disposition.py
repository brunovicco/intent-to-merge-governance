"""Local capture and audit of exact finding records."""
import argparse
from datetime import datetime
import hashlib
import json
from pathlib import Path
import re

from .core import canonical, digest, unique_json_members
from .evidence_inventory import regular_file


PROFILE = "itm-finding-disposition-v1"
PURPOSE = "local-qualification-audit"
CONCLUSIONS = {"false_positive", "confirmed_concern", "indeterminate"}
ACTIONS = {"accept", "reject", "request_review", "withdraw"}


def _fields(record, names, label):
    if type(record) is not dict or record.keys() != set(names.split()):
        raise ValueError(f"invalid {label} fields")


def _text(value, label):
    if type(value) is not str or not value.strip():
        raise ValueError(f"invalid {label}")
    value.encode("utf-8")


def _sha256(value, label):
    if type(value) is not str or not re.fullmatch(r"[0-9a-f]{64}", value):
        raise ValueError(f"invalid {label} digest")


def _timestamp(value):
    _text(value, "record timestamp")
    if not re.fullmatch(r"[0-9]{4}-[0-9]{2}-[0-9]{2}T[0-9]{2}:[0-9]{2}:[0-9]{2}Z", value):
        raise ValueError("expected UTC timestamp with second precision")
    return datetime.fromisoformat(value)


def _ref(ref):
    _fields(ref, "path sha256", "evidence reference")
    path = ref["path"]
    _text(path, "evidence path")
    if any(part in {"", ".", ".."} for part in path.split("/")) or any(c in path for c in "\\:\0"):
        raise ValueError("expected normalized repository-relative evidence path")
    _sha256(ref["sha256"], "evidence")


def _observation(record):
    _fields(record, "report report_collection entry_index entry_sha256 scanner scanner_version "
            "scan_context candidate snapshot artifact rule start_line end_line start_column end_column "
            "classifier_result",
            "observation")
    for key in ("report", "scan_context", "candidate", "snapshot", "artifact"):
        _ref(record[key])
    if record["classifier_result"] is not None:
        _ref(record["classifier_result"])
    if record["report_collection"] is not None:
        _text(record["report_collection"], "report collection")
    _sha256(record["entry_sha256"], "report entry")
    for key in ("scanner", "scanner_version", "rule"):
        _text(record[key], key)
    for key, minimum in (("entry_index", 0), ("start_line", 1), ("end_line", 1)):
        if type(record[key]) is not int or record[key] < minimum:
            raise ValueError(f"invalid {key}")
    if record["end_line"] < record["start_line"]:
        raise ValueError("invalid observation line span")
    start, end = record["start_column"], record["end_column"]
    if (start, end) != (None, None):
        if type(start) is not int or type(end) is not int or min(start, end) < 1:
            raise ValueError("invalid observation columns")
        if record["start_line"] == record["end_line"] and end < start:
            raise ValueError("invalid observation column span")


def _assessment(record):
    _fields(record, "observation reviewer recorded_at conclusion rationale evidence", "assessment")
    _sha256(record["observation"], "observation")
    for key in ("reviewer", "conclusion", "rationale"):
        _text(record[key], key)
    if record["conclusion"] not in CONCLUSIONS:
        raise ValueError("unsupported assessment conclusion")
    _timestamp(record["recorded_at"])
    if type(record["evidence"]) is not list or not record["evidence"]:
        raise ValueError("assessment requires supporting evidence")
    for ref in record["evidence"]:
        _ref(ref)


def _decision(record):
    _fields(record, "assessment maintainer recorded_at action rationale provenance purpose predecessor",
            "decision")
    _sha256(record["assessment"], "assessment")
    for key in ("maintainer", "action", "rationale"):
        _text(record[key], key)
    if record["action"] not in ACTIONS or record["purpose"] != PURPOSE:
        raise ValueError("unsupported decision action or purpose")
    _timestamp(record["recorded_at"])
    _ref(record["provenance"])
    if record["predecessor"] is not None:
        _sha256(record["predecessor"], "predecessor")
    elif record["action"] == "withdraw":
        raise ValueError("withdrawal requires a predecessor")


def record_id(record):
    """Return the canonical content ID used for links within a v1 bundle."""
    return digest(record)


def _index(records, validate, label):
    if type(records) is not list:
        raise ValueError(f"invalid {label} list")
    indexed = {}
    for record in records:
        validate(record)
        identity = record_id(record)
        if identity in indexed:
            raise ValueError(f"duplicate {label} record")
        indexed[identity] = record
    return indexed


def _validate(bundle):
    _fields(bundle, "profile observations assessments decisions", "bundle")
    if bundle["profile"] != PROFILE:
        raise ValueError("unsupported finding disposition profile")
    observations = _index(bundle["observations"], _observation, "observation")
    assessments = _index(bundle["assessments"], _assessment, "assessment")
    decisions = _index(bundle["decisions"], _decision, "decision")

    entries = set()
    for observation in observations.values():
        entry = (observation["scan_context"]["sha256"], observation["report"]["sha256"],
                 observation["report_collection"], observation["entry_index"])
        if entry in entries:
            raise ValueError("conflicting references to the same report entry")
        entries.add(entry)

    for assessment in assessments.values():
        if assessment["observation"] not in observations:
            raise ValueError("assessment references an unknown observation")

    successors = set()
    for decision in decisions.values():
        assessment = assessments.get(decision["assessment"])
        if assessment is None:
            raise ValueError("decision references an unknown assessment")
        if decision["recorded_at"] < assessment["recorded_at"]:
            raise ValueError("decision predates its assessment")
        prior_id = decision["predecessor"]
        slot = (assessment["observation"], prior_id)
        if slot in successors:
            raise ValueError("conflicting decision history")
        successors.add(slot)
        if prior_id is not None:
            prior = decisions.get(prior_id)
            prior_assessment = assessments.get(prior["assessment"]) if prior is not None else None
            if (prior_assessment is None or prior_assessment["observation"] != slot[0]
                    or prior["recorded_at"] >= decision["recorded_at"]):
                raise ValueError("invalid decision predecessor")
            if decision["action"] == "withdraw" and prior["assessment"] != decision["assessment"]:
                raise ValueError("withdrawal must reference its predecessor's assessment")


def _invalid_constant(_):
    raise ValueError("invalid JSON constant")


def _json(data):
    try:
        return json.loads(data.decode("utf-8"), object_pairs_hook=unique_json_members,
                          parse_constant=_invalid_constant)
    except (ValueError, RecursionError):
        raise ValueError("invalid evidence JSON") from None


def encode(bundle):
    """Validate and serialize a v1 capture bundle as canonical UTF-8 JSON."""
    _validate(bundle)
    return canonical(bundle) + b"\n"


def decode(data):
    """Read and validate a v1 capture bundle without consulting live state."""
    bundle = _json(data)
    _validate(bundle)
    return bundle


def _read_evidence(root, ref):
    path = root
    for part in ref["path"].split("/"):
        path = path / part
        if path.is_symlink():
            raise ValueError("symlink in evidence path")
    data = regular_file(path).read_bytes()
    if hashlib.sha256(data).hexdigest() != ref["sha256"]:
        raise ValueError("evidence digest mismatch")
    return data


def audit(bundle, evidence_root):
    """Verify referenced local bytes and present records without changing evidence."""
    _validate(bundle)
    root = Path(evidence_root)
    if root.is_symlink() or not root.is_dir():
        raise ValueError("invalid finding evidence root")
    root = root.resolve()
    checked = set()
    reports = {}

    def verify(ref):
        key = (ref["path"], ref["sha256"])
        if key not in checked:
            _read_evidence(root, ref)
            checked.add(key)

    for observation in bundle["observations"]:
        ref = observation["report"]
        key = (ref["path"], ref["sha256"])
        if key not in reports:
            reports[key] = _json(_read_evidence(root, ref))
        report = reports[key]
        collection = observation["report_collection"]
        if collection is not None:
            report = report.get(collection) if type(report) is dict else None
        index = observation["entry_index"]
        if type(report) is not list or index >= len(report) or type(report[index]) is not dict:
            raise ValueError("missing observation entry in report")
        if digest(report[index]) != observation["entry_sha256"]:
            raise ValueError("observation entry digest mismatch")
        for field in ("scan_context", "candidate", "snapshot", "artifact", "classifier_result"):
            if observation[field] is not None:
                verify(observation[field])

    for assessment in bundle["assessments"]:
        for ref in assessment["evidence"]:
            verify(ref)
    for decision in bundle["decisions"]:
        verify(decision["provenance"])

    return {
        "profile": PROFILE,
        "purpose": PURPOSE,
        "decision_assurance": "recorded_provenance_only",
        "observations": [{"id": record_id(record), **record} for record in bundle["observations"]],
        "assessments": [{"id": record_id(record), **record} for record in bundle["assessments"]],
        "decisions": [{"id": record_id(record), **record} for record in sorted(
            bundle["decisions"], key=lambda item: (item["recorded_at"], record_id(item)))],
    }


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("bundle", type=Path)
    parser.add_argument("--evidence-root", type=Path, required=True)
    args = parser.parse_args(argv)
    try:
        report = audit(decode(args.bundle.read_bytes()), args.evidence_root)
    except (OSError, ValueError, RecursionError):
        parser.exit(2, "finding disposition audit failed: invalid records or evidence\n")
    print(canonical(report).decode("utf-8"))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
