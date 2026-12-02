# Increment 03 local qualification

**Local functional qualification passed within the tested scope.** The exact-source review is renewed for the two new Python files. Automated qualification remains **REVIEW_REQUIRED**. F-03 remains **OPEN**. Integration authorization, publication readiness, production readiness and merge authority are false. First push remains `BLOCKED` and no draft pull request exists. [Maintainer decision](MAINTAINER-DECISION.md) · [Status record](qualification-status.json) · [Provenance](provenance.md)

## Scope and dispositions

ADR 0005 covers an opt-in, offline PAY-104 approval handoff over the existing v2 envelope, challenge registry and policy evaluator. The result is a synthetic diagnostic. The initial independent review recommended **ACCEPT WITH REQUIRED CONDITIONS**. The focused follow-up recommended **READY FOR M3 QUALIFICATION**. M1, M2 and O2–O4 are closed. O1 and the private-helper coupling are deferred to the Increment 06 maintainability backlog. [ADR 0005](../adr/0005-independent-approval-custody.md) · [Contract](../rc2-decision-contracts.md#opt-in-pay-104-approval-handoff)

| Reviewed path | Bytes | SHA-256 |
| --- | --- | --- |
| `src/intent_merge/local_approval.py` | 4210 | `2e61bd07315ce22a810f92d99de0e0ce2d664390441db249093adfc22aca7ffb` |
| `tests/test_local_approval.py` | 18397 | `37efd73d63ef928e12cafcb160162746a9dee3aba45ae748cec2b609bf0bafbe` |
| `docs/adr/0005-independent-approval-custody.md` | 20542 | `16ff3eee30b77cfe83dd9640f18ddc4c352f4a7016f991c5cd9d31772af3d4b0` |
| `docs/rc2-decision-contracts.md` | 7965 | `8e0ecfb961a0a14a5b1d5acb80e727fa6442f340a0144d4d634b88fc8375669b` |

All four files matched the corrected candidate manifest by full digest and size before any record was amended. The candidate changes no tracked source file.

## Exact-source renewal

All 98 existing pins matched. The amendment adds two pins, giving 100 entries, and changes no existing pin. The pin-map digest is `f48fb9a0ba6e3ea47fc0489a5fc5b9fe6c8c81b7a38cfbeece0fd24c436a268b`. A fresh Bandit 1.8.6 scan of `src` and `scripts` reported 59 findings and zero scanner errors, with its exit 1 retained. The finding set equals the Increment 02B scan, and the new module produced none. The unchanged classifier returned `REVIEWED_LAB_BASELINE` with 59 reviewed, no unresolved findings, no missing anchors and no changed source paths. No finding was suppressed or reclassified. [Amendment](applied-source-review-amendment.json) · [Scan](fresh-bandit.json)

## Executed checks

| Check | Result |
| --- | --- |
| Corrected focused selection (8 modules) | 125 passed, including 13 handoff tests |
| Exact-source assertions | 8 passed |
| Collection, recovery and metadata | 19 passed |
| Historical PAY and integrated tests | 1 and 2 passed |
| Frozen RC1 PAY audit | `historical-rc1` audit recomputed the recorded decision with `current_authorization: false` and `merge_authority: false`. The default `current` profile rejected the RC1 evidence |
| Historical report bytes | Six matches: four AMGB files and two operational files |
| Minimal regression | 499 passed, 1 expected telemetry skip, 500 total |
| Telemetry regression | 500 passed |
| Offline lock check and locked offline installs | Passed for minimal and telemetry |
| Scoped static check | Ruff 0.15.20 F821/F822/F823 passed on 32 RC2-changed Python paths |

The runs used CPython 3.11.11, uv 0.12.13 and clean exports with locked offline environments. Functional tests use synthetic transports and temporary state. The full suites ran serially. A first attempt ran them concurrently and both exited 0, but the logs showed an identical duration that was not explained, so the later serial runs are the recorded results. A first focused run from the wrong working directory failed one relative-path test and was rerun from the repository root. [Execution index](execution-index.json)

**Result provenance.** The implementation reported the corrected 125-test selection, and the reviewer reproduced it with six report matches and the RC1 audit. This qualification reran every listed check. The reviewer's identity and independence remain unverified.

## Inventory and evidence

The committed release inventory is a new identity for this checkpoint. It lists 809 tracked paths, and the verifier passed against the final tree. The sealed 798-path distribution baseline and its records under `docs/rc2-distribution/` are unchanged. The prior inventory remains in its signed commit. The Increment 03 evidence package holds 56 files with a checksum set, verified by local readback. It has not been uploaded and no off-host retrieval is claimed. [Evidence index](evidence-index.json)

## Residual limitations

- F-03 stays `OPEN`. The handoff is synthetic. One operator controls the signer, the public trust snapshot, the registry and the evaluator, so it shows no independently administered custody, authenticated human approval or organizational independence.
- A positive `policy_decision.authorized` grants no execution or merge authority.
- Single-use challenges apply within one database. Trusted time and registry continuity belong to F-06.
- The historical Gitleaks classifier stays `REVIEW_REQUIRED`. Fresh Gitleaks, network advisory audits, Docker qualification, CI and the other restricted activities remain `NOT_RUN`.
- The focused follow-up review was delivered in session and no file of it exists. The original standalone review package and raw probes remain unavailable.
- Evidence retention is local and owner-only. Backups and off-host retention are unverified.
