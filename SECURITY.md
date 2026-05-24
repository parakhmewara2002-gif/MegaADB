# Security Policy

## Supported versions

MegaADB releases follow a rolling-main model. The latest tag is the
only version receiving security fixes.

| Version | Supported |
|---|---|
| 7.18.x | ✅ |
| 7.17.x and older | ❌ (please upgrade) |

## Reporting a vulnerability

**Please do not open a public GitHub issue for a security vulnerability.**

Instead, email **<security@megaadb.local>** (or open a GitHub *Security
Advisory* via the Security tab on the repo if you have a GitHub account)
with the following:

1. A clear description of the issue and which version is affected.
2. Reproduction steps or proof-of-concept code.
3. The impact you've observed (RCE? local-only? data exfil? privilege
   escalation? Just a UI bug that misleads users?).
4. Your preferred attribution (real name / handle / anonymous) if/when
   a fix ships.

You should expect:

- An acknowledgement within **3 business days**.
- A status update at least every **14 days** until the issue is resolved.
- Credit in the release notes if you want it.

## Scope

In-scope (please report):

- Remote code execution in any tab handler.
- Tab features that exfiltrate user data without consent (AI keys, chat
  history, ADB device info, files on disk).
- Auto-fix or auto-install paths that fetch + run unsigned binaries.
- Privilege-escalation paths that abuse `sudo` / `pkexec` / Windows UAC
  prompts the app generates.
- Hard-coded credentials / API keys / signing keys in the source tree.
- Insecure default config files written to disk with world-readable
  permissions.

Out-of-scope (please don't report):

- Vulnerabilities in third-party tools we shell out to (adb, scrcpy,
  heimdall, mtkclient, edlclient, rclone, ClamAV, etc.) — report those
  upstream.
- Issues that require physical access to an already-unlocked device.
- "Phishing" the user by asking them to paste their own ADB output —
  that's normal interactive use.
- Pre-existing weaknesses in the user's Python install or OS.

## Hardening guidance for users

If you're shipping MegaADB inside a managed environment:

- Pin the version (`pip install megaadb==7.18.0` or use a frozen
  release binary).
- Disable the AI tabs by removing the API key files
  (`.megaadb_key_*`) — none of the AI features auto-run without a key.
- Disable Auto-Fix's network paths if you don't want it to download
  binaries (Auto-Fix tab → "🔒 No network").
- Audit `requirements.txt` against your allow-list before deploying.
- The PyInstaller binaries published on GitHub Releases are
  **self-signed (Linux/macOS) or unsigned (Windows)** — verify
  checksums and re-sign with your own cert if your org requires it.

## What we do on our end

- All releases are built by GitHub Actions from a tagged commit in
  this repo (no local builds shipped to the public).
- Build artifacts (`.exe`, AppImage, `.app`, wheels) are reproducible:
  the same tag produces byte-identical wheels and near-identical
  binaries (modulo timestamps PyInstaller embeds).
- We don't auto-update — the user must download new versions explicitly.

Thank you for keeping MegaADB and its users safe!
