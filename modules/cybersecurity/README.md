# Cybersecurity & Privacy — Software Operations Library module

Version 1.0.0 | 2026-11-27 | module for `libertylabs-software-library`

## Start here

- [Catalog](CATALOG.md): GitHub-readable index of all 34 entries.
- `index.html`: open locally in a browser for offline searching and filtering. No external scripts or telemetry.
- [catalog.json](catalog.json): machine-readable source of truth for this module.
- [catalog.csv](catalog.csv): spreadsheet-friendly export; not the authoritative master.
- [profiles.json](profiles.json): three Windows pilot profiles.
- [Install-CyberProfile.ps1](Install-CyberProfile.ps1): preview, package source validation and explicitly approved installation.
- [RECOVERY.md](RECOVERY.md): rebuild sequence and security constraints.
- [SHA256SUMS.txt](SHA256SUMS.txt): release integrity inventory (not a digital signature).

## Integrate without overwriting your existing library

Extract this ZIP to a staging folder. Copy the entire `modules/cybersecurity` folder to the root of your existing Git clone, preserving the `modules` parent. If that destination already exists, stop and compare first; do not overwrite it. Do not replace `catalog/software.json`, root README, existing manifests or other files. Add a link from the root README to `modules/cybersecurity/README.md` after reviewing the diff. The 243-entry master catalog was not available for reconciliation; some entries may already exist. Do not claim a combined total until deduplication.

This initial repository bundle uses `libertylabs-software-library`. The earlier master catalog is not included. Import it separately after review and deduplication. Keep custom scripts in their own toolkit repository; link to reviewed versions once their URLs are confirmed.

## Windows deployment

From the repository root, in Windows PowerShell 5.1 or later:

```powershell
.\modules\cybersecurity\Install-CyberProfile.ps1 -Profile windows-core
.\modules\cybersecurity\Install-CyberProfile.ps1 -Profile windows-core -Mode Validate
.\modules\cybersecurity\Install-CyberProfile.ps1 -Profile windows-core -Mode Install
```

Preview is offline and does not call WinGet. Validate queries the named `winget` source and may prompt for source terms; it does not install packages. Install repeats preflight, asks for explicit typed approval, then installs sequentially, with no forced upgrades and no hash bypass. Review displayed publisher, URL, version and hash before approving. It does not enforce a publisher allowlist or pin package versions. Run only after inspecting the script and confirming the device has a trusted, current WinGet client. Do not weaken script execution policy system-wide.

`windows-core` selects Bitwarden, Brave, Signal, VeraCrypt and Cryptomator; `windows-wireguard` and `windows-1password` are separate opt-in profiles. If selecting 1Password instead of Bitwarden, run `windows-core -Exclude bitwarden` and then the `windows-1password` profile. VeraCrypt and Cryptomator may coexist but are different encryption workflows; exclude either if not needed.

## Deployment maturity

All seven WinGet identifiers are candidates until reviewed on the target. No Windows execution or app installation was performed in the release environment. Other entries are reference-only, including Linux apps and infrastructure services; use upstream docs for now. No installation of DNS servers, agents, operating systems, firewall rules, tunnels, disk encryption or identity providers is automated. Linux apt/dnf and container profiles are future enhancements after lab validation. The catalog is not an inventory of installed software.

Microsoft documentation: [WinGet install](https://learn.microsoft.com/en-us/windows/package-manager/winget/install), [show](https://learn.microsoft.com/en-us/windows/package-manager/winget/show), [manifest repository](https://github.com/microsoft/winget-pkgs).
