# Recovery and provisioning runbook

1. Restore a supported OS from verified media. Patch it, enable built-in security protections, confirm network connectivity, and obtain current Git/WinGet from trusted sources.
2. Restore access to the GitHub repository using independently available MFA and recovery codes. Clone a reviewed release or commit; do not execute scripts from a moving branch blindly. Keep an offline copy of recovery documentation and deployment metadata in case GitHub or network access is unavailable.
3. Verify the release file hashes against a separately trusted copy of the checksum list. Review catalog sources and installation scripts; hashes alone do not authenticate provenance.
4. Select the profile, run offline preview, then validate package source metadata. Install only with approval and record actual package versions and outcomes. Export installed applications using `winget export -o <private-path.json> --include-versions` after review; keep machine-specific details private and do not commit credentials. This module installs current versions, not exact historical builds. Availability of old versions is not guaranteed.
5. Restore encrypted configuration backups, account access, and user data independently. Confirm password vault recovery and backup hardware keys. Test applications and record results. Do not restore untrusted browser profiles or unknown binaries blindly.
6. For Linux and self-hosted services, use the official links in the catalog. Design lab deployments with version-pinned packages/images, dedicated credentials, least privilege, tested persistent volumes, configuration backups and a rollback plan before introducing production traffic.
7. Verify actual function: browser and account sign-ins, MFA, VPN connectivity and DNS leaks when configured, decrypt a test file, and restore a sample backup. Installation success alone is not a security acceptance test.

## Data placement and safeguards

GitHub: nonsecret manifests, scripts, sanitized templates and links. Private storage: installers, ISOs, firmware, and sensitive encrypted backups, with independent backups and access controls. Never commit vault exports, recovery codes, tunnel keys, passwords, .env files, private host inventories, API tokens, or unredacted security logs. Keep recovery material available even if the GitHub account or password manager is unavailable.

Do not change production DNS, VPN routing, identity, endpoint enforcement or firewall policy as part of a generic rebuild. Stage each infrastructure change separately and test rollback. No automatic updates of production applications are authorized by this module.

## Roadmap

- Reconcile by normalized tool name and upstream URL against original 243-entry master; retain existing IDs and notes.
- Test profiles in disposable Windows VMs; add version pinning and result logging after acceptance.
- Build separate Ubuntu/Debian and Fedora package manifests and validate package origins; never pipe arbitrary download scripts directly into a privileged shell.
- Add per-service Docker deployment recipes with pinned versions/digests, documented persistent data, and test/rollback checks.
- Link approved scripts from PowerShell-Toolkit by commit; add release validation CI and reviewed catalog updates.
