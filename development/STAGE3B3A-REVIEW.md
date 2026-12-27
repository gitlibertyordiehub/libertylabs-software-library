# LibertyLabs v1.1.0 — Stage 3B.3A catalog research proposals

Baseline: development commit `42e0ce818f621623ca578ebfd3f117428b22084f`.
The hosted Unified Library CI run 51821523004 completed successfully (two jobs).
This stage adds a local research queue and evidence-backed proposal preview,
not a catalog update, release, installation or remote push.

## Research queue

Run from the development worktree:

    python -B scripts/catalog_review.py queue --output <new-external-directory>

The three outputs are research-queue.csv, research-summary.json and
proposal-template.json. Priorities describe deployment relevance, not product
quality or danger: P1 refers to profiles, P2 to other package candidates,
P3 to manual references. Missing fields stay unknown. A template is deliberately
incomplete until a researcher supplies evidence. No network requests occur.

## Completed proposal

The JSON proposal includes the byte hashes of the exact master catalog and
profile file, a review date (YYYY-MM-DD), and 1–50 records. Remove template
records that are not resolved. Each record must have one or more changes, keyed
by `official_url` or `privacy.<field>`. Every change contains `from`, `to`,
`evidence` (1–10 public canonical HTTPS source URLs), and a concise `rationale`
explaining the exact claim supported by those sources.

Only null official URLs or unknown privacy metadata can be enriched here.
Known facts, identities, notes, aliases, categories, package mappings, and
profile membership cannot be revised by this proposal engine. Use a separate
review for corrections or URL normalization. Evidence URLs are structurally
checked, not fetched or fact-checked automatically. Query strings, fragments,
credentials, private-looking hosts and literal IPs are refused for new evidence.
The record review date represents the latest metadata proposal date and does
not assert that every previous claim was reverified.

    python -B scripts/catalog_review.py preview --proposal <completed-json> --output <new-external-directory>

The resulting candidate website and field-level diff remain outside Git.
Check actual publisher documentation, source identity, edition/platform scope,
and whether a claim is supported. Unknown is preferable to speculation.
No proposal is applied to the master catalog.

## Validation and gates

- Existing 47 regression tests are preserved; 13 new proposal tests are added.
- Original master catalog, profiles, Stage 2 preview and existing workflows remain unchanged.
- The existing historical tests still assert the 301-record baseline. Because
  proposals run on an isolated copy, that regression contract remains intact.
  Before an approved proposal changes the canonical catalog, a subsequent
  stage must deliberately split frozen historical invariants from evolving
  metadata tests and refresh the appropriate generated review outputs.
- No commit, push, release, installer execution or Pages deployment.
