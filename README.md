# LibertyLabs Software Library

Discover software. Build repeatable systems. Recover with confidence.

A free-to-browse, curated reference for cybersecurity, privacy, self-hosting and repeatable software deployment. Start with the catalog; no software installation or Git experience is required.

## Start here

| I want to… | Where to go |
|---|---|
| Explore software in my browser | [Searchable website](https://gitlibertyordiehub.github.io/libertylabs-software-library/) (once Pages is enabled) |
| Browse the catalog on GitHub | [Cybersecurity and privacy catalog](modules/cybersecurity/CATALOG.md) |
| Download a verified baseline | [Releases](https://github.com/gitlibertyordiehub/libertylabs-software-library/releases) |
| Suggest software or report a broken link | [New issue](https://github.com/gitlibertyordiehub/libertylabs-software-library/issues/new/choose) |
| Ask a general question | [Discussions](https://github.com/gitlibertyordiehub/libertylabs-software-library/discussions) (once enabled) |
| Contribute a change | [Contribution guide](CONTRIBUTING.md) |

## Available modules

| Module | Coverage | Status |
|---|---|---|
| [Cybersecurity and privacy](modules/cybersecurity/README.md) | 34 resources; three Windows pilot profiles | Catalog and deployment preview verified; actual installations pending |

[JSON catalog](modules/cybersecurity/catalog.json) · [CSV catalog](modules/cybersecurity/catalog.csv) · [Offline HTML](modules/cybersecurity/index.html) · [Recovery runbook](modules/cybersecurity/RECOVERY.md)

## Windows quick start

From a reviewed local clone, inspect the script before running it in a non-elevated PowerShell session:

```powershell
.\modules\cybersecurity\Install-CyberProfile.ps1 -Profile windows-core -Mode Preview
```

Preview does not install software. Validate queries WinGet. Install requires explicit approval and remains a pilot: test in a disposable VM first. Package IDs and upstream metadata require independent verification. Do not weaken system-wide execution policy to run scripts.

## Trust and safety

Catalog inclusion is not a security certification. Obtain software from its official source and verify publisher, signature and checksum where available. Never submit credentials, private network details, machine inventories or unsanitized logs. See [SECURITY.md](SECURITY.md).

## Community

[Contributing](CONTRIBUTING.md) · [Community conduct](CODE_OF_CONDUCT.md) · [Acknowledgments](ACKNOWLEDGMENTS.md) · [Changelog](CHANGELOG.md)

Roadmap: software inventory, catalog reconciliation, Windows/Linux provisioning, self-hosted services and recovery automation. No affiliation with listed vendors is implied. Third-party software retains its own license.


## Unified software library v1.1.0

The unified catalog includes 301 records, 9 candidate profiles and a browser-based deployment-plan builder. The original cybersecurity library and installer remain unchanged. No unified automated installer is included.

- [Unified catalog source and exports](docs/library/)
- [v1.1.0 release notes](docs/library/RELEASE-NOTES.md)
