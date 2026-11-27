# LibertyLabs Software Library

A curated software catalog and repeatable deployment reference for workstations, servers, virtual machines and OS recovery.

## Available modules

| Module | Contents | Status |
|---|---|---|
| [Cybersecurity and privacy](modules/cybersecurity/README.md) | 34 resources, three Windows pilot profiles | Catalog ready; installation testing pending |

- [Browse the cybersecurity catalog](modules/cybersecurity/CATALOG.md)
- [Download or open the offline searchable catalog](modules/cybersecurity/index.html) (open locally after cloning)
- [Machine-readable catalog](modules/cybersecurity/catalog.json)
- [Recovery runbook](modules/cybersecurity/RECOVERY.md)

## Quick start (Windows)

From a reviewed local clone, inspect the script before running it in PowerShell:

```powershell
.\modules\cybersecurity\Install-CyberProfile.ps1 -Profile windows-core -Mode Preview
```

Preview does not install software. Validate queries WinGet; Install requires explicit approval. Package IDs and installs require target testing. No production network changes are automated.

## Roadmap

Import and reconcile the earlier master catalog; add Windows and Linux role profiles; verify upstream sources and package versions; test in disposable VMs; add configuration recovery and acceptance tests.

## Security

This repository is intended for nonsecret references and reusable automation only. Keep machine-specific inventories, credentials, recovery codes, VPN configuration and sensitive backups outside Git. See [SECURITY.md](SECURITY.md).
