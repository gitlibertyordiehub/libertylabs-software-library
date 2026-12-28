# Stage 3C.1 — v1.1.0 public release preparation

This release rehearsal builds the unified catalog at `docs/library/`, preserving
the original `docs/catalog.html` byte-for-byte as the cybersecurity module mirror.
The existing homepage receives one additive link to the unified catalog and the
README receives a small release section. The v1.0.0 cybersecurity module, installer,
checksums, and integrity workflow remain unchanged.

The public snapshot is generated from the accepted schema-2 master and profiles.
Catalog data, profile membership, package candidates, and review backlog are
identical to the accepted development catalog. A public-specific generator changes
presentation and release metadata, adds release notes, and recomputes the
manifest. Every catalog entry remains a candidate. No deployment execution,
software safety certification, or claim of complete metadata coverage is made.

The existing 70 tests remain, and ten release-specific tests verify deterministic
public generation, checked-in public artifact bytes, manifest integrity, navigation,
source exports, release metadata, cybersecurity mirror/checksums, and refusal to
overwrite or accept tampered files. Existing CI executes the expanded suite.
No workflow needs to be changed. The release rehearsal itself occurs outside Git;
publication, merge, tagging, Pages configuration and release creation are separate
explicit approval gates.
