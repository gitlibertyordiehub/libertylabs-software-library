# Contributing

Thank you for helping improve the library. You do not need to submit code to contribute.

## Suggest a tool or correction

Use [the issue templates](https://github.com/gitlibertyordiehub/libertylabs-software-library/issues/new/choose). Include the official website, upstream repository (if any), purpose, supported platforms, licensing or cost if known, and any relevant security or privacy limitations. Distinguish firsthand testing from a recommendation. Disclose any affiliation; do not use referral links or unofficial download mirrors.

## Submit a pull request

1. Open an issue for substantial changes, then fork and create a focused branch.
2. Update the JSON, CSV, Markdown and offline HTML representations consistently. Keep IDs unique and profile references valid.
3. When changing the cybersecurity HTML, copy it byte-for-byte to `docs/catalog.html`. Update the eight-file SHA-256 manifest for reviewed module changes, using LF line endings. Do not regenerate hashes merely to hide a mismatch.
4. Review the diff for secrets, malicious URLs, unexpected executables and personal information. Never submit workstation-specific inventories or unredacted logs.
5. Describe the change, cite official sources and report what was tested. Do not claim installation success without evidence.

Maintainers review submissions before merging. Automated checks are supplementary; they are not malware analysis or a substitute for independent review. Do not execute untrusted contributor scripts on production systems. Do not submit material you lack rights to share. Confirm the repository's license before submitting code.

For security concerns, follow [SECURITY.md](SECURITY.md). For general questions, use Discussions once enabled.
