# Accepted experimental residual limitations

- The audit checks digests and record relationships against supplied bytes. The caller controls the bundle and evidence directory and is responsible for file stability during audit.
- Reviewer and maintainer attribution are asserted. The profile provides no authenticated identity, independent approval custody, externally established authority or authority enforcement.
- The audit detects missing referenced predecessors and competing successors in the supplied bundle. An omitted terminal decision can be undetectable. Retain snapshots when appending records.
- Evidence formats and scanner-specific fields require interpretation by the reviewer. The audit does not evaluate current applicability, expiry, risk acceptance or qualification eligibility. Use redacted evidence and keep captured rationales free of matched values.
- Increment 01 limitations still apply, including backend lifecycle differences and trusted repository-owned fixtures for the recorded B102 residual. F-01 is `PARTIALLY_REMEDIATED` and F-02 is `REMEDIATED_WITHIN_TESTED_SCOPE`.
- The individual Gitleaks disposition and automated `REVIEW_REQUIRED` result retain their documented scopes. Capture-and-audit records have no qualification-policy consumer.

[Increment 01 residual register](../rc2-increment-01-qualification/residual-limitations.md) · [Increment 01B.1 design](../rc2-increment-01b1-finding-disposition.md)
