"""Worker for repository-owned application fixtures."""

import copy
import importlib
import importlib.util
import json
import math
import os
from pathlib import Path
import sys
from types import ModuleType


def payment(module, case):
    store = {}
    observations = []
    for operation, *args in case["operations"]:
        try:
            if operation == "authorize":
                value = module["authorize"](*args)
            else:
                value = module["register"](store, *args)
        except Exception as exc:
            result = {"error": type(exc).__name__}
        else:
            result = {"value": copy.deepcopy(value)}
        observations.append({**result, "store": copy.deepcopy(store)})
    return observations


def function(module, case):
    args = copy.deepcopy(case["args"])
    target = module[case["function"]]
    try:
        value = target(*args)
    except Exception as exc:
        result = {"error": type(exc).__name__}
    else:
        result = {"value": copy.deepcopy(value)}
    return {"result": result, "args": copy.deepcopy(args)}


def json_value(value):
    """Validate the original type before JSON can coerce it."""
    if type(value) is list:
        return all(json_value(item) for item in value)
    if type(value) is dict:
        return all(type(key) is str and json_value(item) for key, item in value.items())
    return (value is None or type(value) in (bool, int, str)
            or type(value) is float and math.isfinite(value))


def load_application(spec, context):
    if context == "package_import":
        return vars(importlib.import_module(spec.name))

    code = spec.loader.get_code(spec.name)
    module = ModuleType("__main__")
    module.__spec__ = spec
    module.__file__ = spec.origin
    module.__cached__ = spec.cached
    module.__loader__ = spec.loader
    module.__package__ = spec.parent
    sys.modules["__main__"] = module
    try:
        exec(code, vars(module))
    except SystemExit as exc:
        if exc.code is not None and not (isinstance(exc.code, int) and exc.code == 0):
            raise
    return vars(module)


def collect(configuration):
    module_name = configuration["module"]
    context = configuration["context"]
    if context not in ("package_import", "module_launch"):
        raise ValueError("unsupported application context")
    root = Path(__file__).parent / "source"
    sys.path.insert(0, str(root))
    expected_path = root.joinpath(*module_name.split(".")).with_suffix(".py")
    argv = configuration["argv"] if context == "module_launch" else []
    sys.argv[:] = ["-m" if context == "module_launch" else str(expected_path), *argv]
    spec = importlib.util.find_spec(module_name)
    if spec is None or not spec.origin or Path(spec.origin) != expected_path:
        raise ValueError("application module does not resolve to the declared source")
    sys.argv[0] = spec.origin
    try:
        module = load_application(spec, context)
    except (Exception, SystemExit):
        return {"status": "application_failed", "observations": None}

    observe = {"payment": payment, "function": function}[configuration["adapter"]]
    cases = configuration["cases"]
    if observe is function and any(case["function"] not in module for case in cases):
        return {"status": "application_failed", "observations": None}
    observations = {case["id"]: observe(module, case) for case in cases}
    if not json_value(observations):
        return {"status": "invalid_output", "observations": None}
    return {"status": "ok", "observations": observations}


def main():
    configuration = json.load(sys.stdin)
    # The worker keeps the original stdout pipe for the observation protocol.
    # Application stdout, including writes to fd 1, shares the bounded log pipe.
    with os.fdopen(os.dup(1), "w", encoding="utf-8") as protocol:
        sys.stdout.flush()
        os.dup2(2, 1)
        with open(os.devnull, "rb") as null:
            os.dup2(null.fileno(), 0)
        json.dump(collect(configuration), protocol, sort_keys=True, allow_nan=False)


if __name__ == "__main__":
    main()
