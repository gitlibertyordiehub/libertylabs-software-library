# LibertyLabs v1.1.0 — Stage 3B.3C metadata consolidation candidate

This checkpoint is a proposed integration, not an application safety
certification or authorization to publish/install. The master in the candidate
tree is the exact independent replay of two sealed proposal ledgers on the
frozen Stage 2D.2 catalog. Both retain their original evidence/rationales and
review dates. Unknown values are not positive assurances.

- Batch 05 includes Batches 01–05: 49 profile-priority records, 179 fields.
- Batch 06: 11 other mapped records, 75 fields; no overlapping identifiers.
- Combined: 301 records, 9 profiles, 60 mapped entries, 120 official-source
  candidates, 254 explicitly proposed field changes, 91 evidence-bearing records.
- 241 manual-reference entries, core identity fields, package identifiers,
  existing known metadata, profile bytes and historical Stage 2D.2 preview
  remain unchanged. Only absent source URLs and unknown metadata are enriched,
  with associated evidence and review-date updates.
- The GNU Screen upstream homepage was corroborated from its packaged manpage
  and Debian metadata; the site could not independently be retrieved during
  research. No blanket claim about telemetry, security, software availability,
  compatibility, license applicability, or offline scope is made.

## Historical and evolving tests

The previously accepted Stage 2D.2 master is preserved byte-for-byte under
`development/baselines/STAGE2D2-master.json`. Two historical tests (original
record hashes after removing the documented aliases, and historical preview
payload) now reference that frozen master with an explicit hash check.
The known-metadata rejection test uses a review date no earlier than the
selected record's latest review, so it actually exercises the intended
unknown-only guard. A new stale-date test explicitly tests the date guard.

The original 60 tests are run against the original fixture before rehearsal.
All 60 test methods are retained in the candidate suite, with ten new
integration checks. The check suite verifies exact proposal hashes/replay,
unchanged known metadata/identities/manual records/mappings, plan output,
profile and historical input bytes, evidence/rationale ledger retention,
coverage and stale-date handling. Existing site CI and workflows are unchanged.
Future metadata changes must extend or deliberately checkpoint the replay
contract instead of bypassing the tests.

## Human review and authorization

Evidence is structurally validated, not fetched or independently verified by
the consolidation script. Review the field-level diff and its sources, including
platform/edition scope and unresolved claims, before approval. This stage
creates an isolated rehearsal and an external candidate-file tree.
It does not stage, commit, push, change the public website, install software,
or record human approval. A separate acceptance step must verify the exact
candidate bytes and authorized Git changes before integration.
