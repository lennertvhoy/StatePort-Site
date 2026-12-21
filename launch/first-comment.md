# First comment (EN) — draft for 0.1.0-alpha.28

StatePort (an open-source local browser app that keeps AI-assisted work in plain files on your own computer): https://lennertvhoy.github.io/StatePort-Site/

Want plain-file workflows right away without installing StatePort or WSL? Clone the standalone templates on GitHub:
- ProjectState: https://github.com/lennertvhoy/ProjectState_Template
- StudyState: https://github.com/lennertvhoy/StudyState_Template

StatePort 0.1.0-alpha.28 targets Linux x86-64 and Windows 11 x64 with WSL2 (Windows Subsystem for Linux 2) and Ubuntu 24.04 (systemd enabled). It keeps the four bundled starter apps usable offline without an AI account.
Download guide and checksum verification: https://lennertvhoy.github.io/StatePort-Site/download/
Status note: local `0.1.0-alpha.28` build checksums are verified (unsigned); replace with the live GitHub Release tag and `SHA256SUMS` link after publication before posting.

Earlier releases (`Layer 9 Preview 1.1`, `Layer 9 Preview 1`, and signed `0.1.0-alpha.26`) stay archived for history. Physical 16 GB Windows 11 PC testing, cold reboot survival on `0.1.0-alpha.28`, and manual sign-off remain open. Release status: https://lennertvhoy.github.io/StatePort-Site/releases/

Verify downloads before extracting:
- Linux: `sha256sum --check SHA256SUMS --ignore-missing`
- Windows PowerShell: `Get-FileHash -Algorithm SHA256 .\StatePort-Windows.zip`

Bugs and feedback: https://github.com/lennertvhoy/StatePort-Site/issues
Private security reports: https://github.com/lennertvhoy/StatePort-Site/security/advisories/new

---

# Eerste reactie (NL) — ontwerp voor 0.1.0-alpha.28

StatePort (een open-source lokale browserapp die AI-ondersteund werk in gewone bestanden op je eigen computer bewaart): https://lennertvhoy.github.io/StatePort-Site/

Liever meteen aan de slag met de losse sjablonen, zonder StatePort of WSL te installeren? Kloon ze rechtstreeks op GitHub:
- ProjectState: https://github.com/lennertvhoy/ProjectState_Template
- StudyState: https://github.com/lennertvhoy/StudyState_Template

StatePort 0.1.0-alpha.28 richt zich op Linux x86-64 en Windows 11 x64 met WSL2 (Windows Subsystem for Linux 2) en Ubuntu 24.04 (met systemd actief). De vier meegeleverde starters werken offline en zonder AI-account.
Downloadgids en controle van de checksums: https://lennertvhoy.github.io/StatePort-Site/download/
Opmerking: de lokale `0.1.0-alpha.28`-checksums zijn gecontroleerd (niet ondertekend); vul pas na publicatie de echte GitHub-releasetag en `SHA256SUMS`-link in voordat je plaatst.

Oudere versies (`Layer 9 Preview 1.1`, `Layer 9 Preview 1` en het gesigneerde `0.1.0-alpha.26`) blijven bewaard als archief. Testen op een fysieke Windows 11-pc van 16 GB, overleven van een koude herstart op `0.1.0-alpha.28` en de uiteindelijke aanvaarding staan nog open. Volledig overzicht: https://lennertvhoy.github.io/StatePort-Site/releases/

Controleer downloads eerst voor je ze uitpakt:
- Linux: `sha256sum --check SHA256SUMS --ignore-missing`
- Windows PowerShell: `Get-FileHash -Algorithm SHA256 .\StatePort-Windows.zip`

Fouten en suggesties: https://github.com/lennertvhoy/StatePort-Site/issues
Beveiligingsproblemen privé melden: https://github.com/lennertvhoy/StatePort-Site/security/advisories/new
