# LibertyLabs v1.1.0 Stage 2D.2 — isolated review candidate

Accepted Stage 2C base SHA-256: 53c26df10f7491e9d2cbbd2d99101dcbf64795aff069a9fd0ba0cfc35d878fa8

## Scope

- 301 candidate records: 276 base records retained (seven alias-only updates), 25 new names.
- Nine existing deployment profiles are byte-for-byte unchanged. No new package identifiers or executable installers.
- Existing category vocabulary reused; no new categories required. Each new record contains an upstream or official publisher source.
- Source evidence supports the recorded claims only. Unknown values are not guarantees of privacy, compatibility, availability, price or safety. No independent runtime monitoring or package installation was performed.
- Fritzing is open source but official binary downloads are paid. Revo and Resolve have free and paid editions. SD Memory Card Formatter has restrictive vendor terms; it remains a link-only candidate. ExifCleaner reports unsigned builds.
- AnythingLLM Desktop and server/Docker are separate deployment identities. The unqualified family name is deliberately not mapped to one entry. Joplin aliases refer to the client application, not Joplin Server; the Synology Drive alias identifies the client within the existing client/service family entry.
- No inventory reports, registry keys, installed versions, device identifiers, hostnames, credentials, private network baseline or application-to-machine associations are included.
- Prior Stage 2 and 2C notes are historical. This review supersedes their counts but preserves all remaining review issues, including the desktop clock identity questions.
- The change set contains only public candidate IDs, approved aliases and their public sources, and hashes of existing catalog records/profiles for regression checks.

## Verify and preview

From the extracted review directory:

    python -B scripts/catalog_tool.py validate
    python -B -m unittest discover -s tests -v

Open preview/index.html locally and search for FreeCAD, Fritzing, CHIRP, QElectroTech, Everything and Tabby.
The preview is pre-generated and local-only. It contacts no remote services on load; vendor evidence links are followed only by intentional user clicks.
If deliberately editing, regenerate the preview before rerunning the full test suite and regenerate the manifest for the changed review. This baseline must not be overlaid onto the live repository or published before source/privacy review and Stage 3 integration.
