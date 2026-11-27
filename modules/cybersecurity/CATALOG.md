# Cybersecurity catalog

34 entries: 20 from the reel, 14 supplemental. Package IDs are candidates pending on-target review. A link is not an endorsement or deployment authorization.

## Identity

| Tool | Source | Deployment | Notes |
|---|---|---|---|
| [Bitwarden](https://bitwarden.com/) | reel · [Upstream](https://github.com/bitwarden/clients) | Bitwarden.Bitwarden | Select one primary password manager. Backup recovery material offline. |
| [1Password](https://1password.com/) | reel | AgileBits.1Password | Alternative to Bitwarden; subscription and account setup separate. |
| [YubiKey](https://www.yubico.com/) | reel | Manual / vendor guide | Register two FIDO2 keys; verify recovery before removing existing factors. |
| [Vaultwarden](https://github.com/dani-garcia/vaultwarden) | supplement · [Upstream](https://github.com/dani-garcia/vaultwarden) | Manual / vendor guide | Unofficial Bitwarden-compatible server; TLS, backups and recovery required. |
| [authentik](https://goauthentik.io/) | supplement · [Upstream](https://github.com/goauthentik/authentik) | Manual / vendor guide | Identity-provider rollout requires break-glass access and rollback. |

## Operating systems

| Tool | Source | Deployment | Notes |
|---|---|---|---|
| [Tails](https://tails.net/) | reel | Manual / vendor guide | Verify download; separate boot media, not a package for an existing OS. |
| [Fedora](https://fedoraproject.org/) | reel | Manual / vendor guide | Verify installation media; use supported release; OS install is destructive if misdirected. |

## VPN and DNS privacy

| Tool | Source | Deployment | Notes |
|---|---|---|---|
| [Proton VPN](https://protonvpn.com/) | reel | Manual / vendor guide | Alternative commercial VPN; account and routing policies require review. |
| [WireGuard](https://www.wireguard.com/) | reel | WireGuard.WireGuard | Installing client does not configure tunnels; keep private keys out of Git. |
| [DNSCrypt](https://dnscrypt.info/) | reel · [Upstream](https://github.com/DNSCrypt/dnscrypt-proxy) | Manual / vendor guide | Review resolver and local DNS design; no automatic DNS changes. |
| [DNS over HTTPS](https://www.rfc-editor.org/rfc/rfc8484) | reel | Manual / vendor guide | Encrypted DNS, not all traffic. Browser DoH can bypass local filters. |

## DNS filtering

| Tool | Source | Deployment | Notes |
|---|---|---|---|
| [NextDNS](https://nextdns.io/) | reel | Manual / vendor guide | Review upstream trust, logging and policy. Do not configure production DNS blindly. |
| [Quad9](https://quad9.net/) | reel | Manual / vendor guide | Threat-blocking resolver; review resolver addresses and policy. |
| [Pi-hole](https://pi-hole.net/) | reel · [Upstream](https://github.com/pi-hole/pi-hole) | Manual / vendor guide | DNS sinkhole; deploy on isolated test host first; not media hosting. |
| [AdGuard Home](https://adguard.com/en/adguard-home/overview.html) | supplement · [Upstream](https://github.com/AdguardTeam/AdGuardHome) | Manual / vendor guide | Alternative to Pi-hole; verify DNS failover before cutover. |
| [Unbound](https://nlnetlabs.nl/projects/unbound/about/) | supplement · [Upstream](https://github.com/NLnetLabs/unbound) | Manual / vendor guide | Validating resolver; configure and test on isolated network. |

## Browsing

| Tool | Source | Deployment | Notes |
|---|---|---|---|
| [Brave](https://brave.com/) | reel · [Upstream](https://github.com/brave/brave-browser) | Brave.Brave | Review browser privacy and update settings. |
| [Tor Browser](https://www.torproject.org/) | reel | Manual / vendor guide | Use official signed distribution; anonymity depends on behavior and threat model. |

## Messaging and email

| Tool | Source | Deployment | Notes |
|---|---|---|---|
| [Signal](https://signal.org/) | reel · [Upstream](https://github.com/signalapp/Signal-Desktop) | Signal.Signal | Desktop must link to mobile account; E2EE by default. |
| [Telegram](https://telegram.org/) | reel · [Upstream](https://github.com/telegramdesktop/tdesktop) | Manual / vendor guide | Normal chats and groups are not end-to-end encrypted; Secret Chats are device-specific. |
| [Proton Mail](https://proton.me/mail) | reel | Manual / vendor guide | External email is not automatically E2EE; plan recovery. |

## Encryption

| Tool | Source | Deployment | Notes |
|---|---|---|---|
| [VeraCrypt](https://veracrypt.fr/) | reel · [Upstream](https://github.com/veracrypt/VeraCrypt) | IDRIX.VeraCrypt | Installation only; do not encrypt disks or create containers automatically. |
| [Cryptomator](https://cryptomator.org/) | supplement · [Upstream](https://github.com/cryptomator/cryptomator) | Cryptomator.Cryptomator | Client-side cloud vault; preserve recovery key and validate restores. |

## Privacy and exposure

| Tool | Source | Deployment | Notes |
|---|---|---|---|
| [Have I Been Pwned](https://haveibeenpwned.com/) | reel | Manual / vendor guide | Check breach exposure; do not commit personal addresses or results. |
| [Manual data broker opt-outs](https://consumer.ftc.gov/articles/what-know-about-people-search-sites-sell-your-information) | reel | Manual / vendor guide | Use individual verified broker opt-outs; minimize data disclosure. |
| [SimpleLogin](https://simplelogin.io/) | supplement · [Upstream](https://github.com/simple-login/app) | Manual / vendor guide | Email aliases; keep account recovery independent of a single alias provider. |

## Monitoring

| Tool | Source | Deployment | Notes |
|---|---|---|---|
| [Wazuh](https://wazuh.com/) | supplement · [Upstream](https://github.com/wazuh/wazuh) | Manual / vendor guide | Manager/indexer/dashboard and agent roles require separate design. |
| [CrowdSec](https://crowdsec.net/) | supplement · [Upstream](https://github.com/crowdsecurity/crowdsec) | Manual / vendor guide | Begin in detection-only mode; enforcement may block legitimate access. |
| [Suricata](https://suricata.io/) | supplement · [Upstream](https://github.com/OISF/suricata) | Manual / vendor guide | Passive IDS first; IPS requires explicit review. |
| [Zeek](https://zeek.org/) | supplement · [Upstream](https://github.com/zeek/zeek) | Manual / vendor guide | Passive network telemetry; restrict access to sensitive logs. |
| [Portmaster](https://safing.io/) | supplement · [Upstream](https://github.com/safing/portmaster) | Manual / vendor guide | Endpoint firewall/DNS interaction; test before deploying. |

## Vulnerability management

| Tool | Source | Deployment | Notes |
|---|---|---|---|
| [Greenbone / OpenVAS](https://www.greenbone.net/) | supplement · [Upstream](https://github.com/greenbone) | Manual / vendor guide | Scan only authorized assets; schedule scans to avoid disruptions. |
| [Lynis](https://cisofy.com/lynis/) | supplement · [Upstream](https://github.com/CISOfy/lynis) | Manual / vendor guide | Audit tool; review findings before changing configuration. |
| [Trivy](https://trivy.dev/) | supplement · [Upstream](https://github.com/aquasecurity/trivy) | Manual / vendor guide | Scan containers and dependencies; findings require triage. |

