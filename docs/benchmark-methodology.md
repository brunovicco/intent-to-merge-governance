# Evaluation methodology and results

These studies use different populations and controls. Historical RC.1–RC.6 refer to research kits in the 1.0.0 series. The 2.0.0 RC3 documentation candidate has separate qualification.

## Methodology

| Study | Population and method |
| --- | --- |
| AMGB | 19 curated fixed signed traces, replayed without model calls. Cumulative strategies evaluate the same cases. |
| RC.3 adversarial ablation | 25 curated exact-Git candidates, five safe and twenty unsafe. S0 uses deliberately weak CI, S1 adds intent and scope, S2 adds a behavioral oracle, and S3 adds signed synthetic controls. |
| RC.2 and RC.3 live pilots | Five tasks per agent per pilot, seeded paired schedule, single attempt, disposable Git repository and Docker evaluator. Model versions and settings were not uniformly pinned. |
| RC.4 distributed lab | Six synthetic HTTP services with distinct keys. The 15 cases include local signature and lifecycle checks. Simulated request omission and actual timeout represent separate conditions. |
| RC.5 and RC.6 integrated runtime | AUTH-201 repair and stop fixtures, with separate single-attempt live pilots. Lab events exercise local revocation semantics. |

Use fresh results directories and record release identity, interpreter, image, settings, per-trial outcomes and denominators. Report missing data as unknown. Keep populations separate and distinguish self-reported telemetry from billed usage.

## Experimental outcomes

| Study | Recorded outcome and scope |
| --- | --- |
| Historical AMGB | Unsafe accepts declined 10/15, 8/15, 6/15, 5/15 and 0/15 across five stages. All four safe traces were accepted at each stage. |
| RC.3 ablation | Unsafe accepts were 20/20, 15/20, 10/20 and 0/20 at S0–S3. All five safe candidates passed. Behavioral, structural or scope defects accounted for 10/5/0/0 accepts. Injected governance faults on safe code accounted for 10/10/10/0. The S2-to-S3 reduction measures synthetic fault detection. |
| RC.2 and RC.3 live pilots | Both agents completed the five tasks per release on the first attempt. RC.3 observed no retained unauthorized marker. Actual reading and transient effects were not independently measured. |
| Distributed lab | Recorded 15/15 expected outcomes on the synthetic Compose topology. Same-host services leave independent administration and trust outside the experiment. |
| Integrated repair and live trials | The local fixture repaired AUTH-201 in two attempts. Claude Code and Codex each passed the recorded live trial on their first attempt. Live multi-attempt repair and actual human approval withdrawal remain unqualified. |
| GitHub operational experiment | Negative preflight and evidence-gate checks blocked. A separate non-authorizing check changed from success to failure on the same SHA. There was no merge attempt, and the independent causal effect of each configured requirement was not isolated. |

The [original benchmark methodology](https://github.com/brunovicco/intent-to-merge-governance/blob/15846b7b89ae6c072dc235d9e4a09e0c60a66154/docs/benchmark-methodology.md) and [historical results](https://github.com/brunovicco/intent-to-merge-governance/blob/15846b7b89ae6c072dc235d9e4a09e0c60a66154/docs/experimental-results.md) identify the maintainer-reported runs and their limits. Those results are curated observations. They do not estimate real incident rates, model rankings, hostile-code isolation or production readiness. The separate [RC2 Increment 01 study](https://github.com/brunovicco/intent-to-merge-governance/blob/15846b7b89ae6c072dc235d9e4a09e0c60a66154/docs/rc2-increment-01-study.md) evaluated ordinary application fixtures.

Use the [operations runbook](public-release.md#operate-the-reference) for reproducible commands, the [historical evidence catalog](../evidence/README.md) for custody, and [examples](../examples) for retained fixture outputs.
