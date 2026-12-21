# First comment (EN) — draft for 0.1.0-alpha.35

StatePort (an open-source local browser app that keeps AI-assisted work in plain files on your own computer): https://lennertvhoy.github.io/StatePort-Site/

Want plain-file workflows right away without installing StatePort or WSL? Clone the standalone templates on GitHub:
- ProjectState: https://github.com/lennertvhoy/ProjectState_Template
- StudyState: https://github.com/lennertvhoy/StudyState_Template

StatePort 0.1.0-alpha.35 targets Linux x86-64 and Windows 11 x64 with WSL2 (Windows Subsystem for Linux 2) and Ubuntu 24.04 (systemd enabled). It bundles a prebuilt browser interface (zero Node.js required on install) and 10 offline, standard-library starter apps (`audience-lab`, `decision-log`, `expense-ledger`, `handoff-book`, `incident-postmortem`, `lesson-prep`, `meeting-notes`, `reading-queue`, `recall-practice`, `renewal-calendar`) usable without an AI account. All 6 coding CLIs (`opencode`, `codex`, `claude`, `agy`, `pi`, `gemini`) now run with network isolation (`--unshare-net` / `--network none`) behind an allowlisted egress relay, `/dev/null` secret masking, Landlock plus seccomp `io_uring` blocking, live kernel/bubblewrap self-checks, and staged edit proposals with risk-tier badges.
Download guide and checksum verification: https://lennertvhoy.github.io/StatePort-Site/download/
Status note (draft, never posted): unsigned prerelease `v0.1.0-alpha.35` (source `e53f778045d9a9bc084c09a7fa4e05a7484ea306`, audited public snapshot `12b9ffc0faf06d02ea66e91d3deffc80ea503fb6`) at https://github.com/lennertvhoy/StatePort-Site/releases/tag/v0.1.0-alpha.35 (`SHA256SUMS`: https://github.com/lennertvhoy/StatePort-Site/releases/download/v0.1.0-alpha.35/SHA256SUMS). The archived Alpha.26 one-line installer (`download/install.sh`, SHA-256 `a1cd19571745631b3537c9458f1338c8231984870556fc34e3c5973bf16ecc5a`) installs only `0.1.0-alpha.26`, not `v0.1.0-alpha.35`.

Earlier releases (`Layer 9 Preview 1.1`, `Layer 9 Preview 1`, and signed `0.1.0-alpha.26`) stay archived for history. Physical 16 GB Windows 11 PC testing, cold reboot survival on `0.1.0-alpha.35`, blind 5-user usability testing, and independent security review remain open. Release status: https://lennertvhoy.github.io/StatePort-Site/releases/

Verify downloads before extracting:
- Linux: `sha256sum --check SHA256SUMS --ignore-missing`
- Windows PowerShell: `Get-FileHash -Algorithm SHA256 .\StatePort-Windows.zip`

Bugs and feedback: https://github.com/lennertvhoy/StatePort-Site/issues
Private security reports: https://github.com/lennertvhoy/StatePort-Site/security/advisories/new

---

# Eerste reactie (NL) — ontwerp voor 0.1.0-alpha.35

StatePort (een open-source lokale browserapp die AI-ondersteund werk in gewone bestanden op je eigen computer bewaart): https://lennertvhoy.github.io/StatePort-Site/

Liever meteen aan de slag met de losse sjablonen, zonder StatePort of WSL te installeren? Kloon ze rechtstreeks op GitHub:
- ProjectState: https://github.com/lennertvhoy/ProjectState_Template
- StudyState: https://github.com/lennertvhoy/StudyState_Template

StatePort 0.1.0-alpha.35 richt zich op Linux x86-64 en Windows 11 x64 met WSL2 (Windows Subsystem for Linux 2) en Ubuntu 24.04 (met systemd actief). De release bevat een vooraf gebouwde browserinterface (zonder Node.js bij de installatie) en 10 offline starters (`audience-lab`, `decision-log`, `expense-ledger`, `handoff-book`, `incident-postmortem`, `lesson-prep`, `meeting-notes`, `reading-queue`, `recall-practice`, `renewal-calendar`) die werken zonder AI-account. Alle 6 command-line AI-tools (`opencode`, `codex`, `claude`, `agy`, `pi`, `gemini`) draaien nu met netwerkisolatie (`--unshare-net` / `--network none`) achter een proxy met toegelaten bestemmingen, afscherming van geheime bestanden met `/dev/null`, Landlock plus een seccomp-blokkade op `io_uring`, een live controle van kernel en bubblewrap, en wijzigingsvoorstellen met risicolabels.
Downloadgids en controle van de checksums: https://lennertvhoy.github.io/StatePort-Site/download/
Opmerking (ontwerp, niet geplaatst): niet-ondertekende prerelease `v0.1.0-alpha.35` (bron `e53f778045d9a9bc084c09a7fa4e05a7484ea306`, gecontroleerde publieke momentopname `12b9ffc0faf06d02ea66e91d3deffc80ea503fb6`) via https://github.com/lennertvhoy/StatePort-Site/releases/tag/v0.1.0-alpha.35 (`SHA256SUMS`: https://github.com/lennertvhoy/StatePort-Site/releases/download/v0.1.0-alpha.35/SHA256SUMS). De gearchiveerde Alpha.26-installer (`download/install.sh`, SHA-256 `a1cd19571745631b3537c9458f1338c8231984870556fc34e3c5973bf16ecc5a`) installeert enkel `0.1.0-alpha.26`, niet `v0.1.0-alpha.35`.

Oudere versies (`Layer 9 Preview 1.1`, `Layer 9 Preview 1` en het gesigneerde `0.1.0-alpha.26`) blijven bewaard als archief. Testen op een fysieke Windows 11-pc van 16 GB, overleven van een koude herstart op `0.1.0-alpha.35`, een blinde test met 5 gebruikers en een onafhankelijke veiligheidsanalyse staan nog open. Volledig overzicht: https://lennertvhoy.github.io/StatePort-Site/releases/

Controleer downloads eerst voor je ze uitpakt:
- Linux: `sha256sum --check SHA256SUMS --ignore-missing`
- Windows PowerShell: `Get-FileHash -Algorithm SHA256 .\StatePort-Windows.zip`

Fouten en suggesties: https://github.com/lennertvhoy/StatePort-Site/issues
Beveiligingsproblemen privé melden: https://github.com/lennertvhoy/StatePort-Site/security/advisories/new
