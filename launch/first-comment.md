# First comment (EN) — draft for 0.1.0-alpha.36

StatePort (an open-source local browser app that keeps AI-assisted work in plain files on your own computer): https://lennertvhoy.github.io/StatePort-Site/

Want plain-file workflows right away without installing StatePort or WSL? Clone the standalone templates on GitHub:
- ProjectState: https://github.com/lennertvhoy/ProjectState_Template
- StudyState: https://github.com/lennertvhoy/StudyState_Template

StatePort 0.1.0-alpha.36 targets Linux x86-64 and Windows 11 x64 with WSL2 (Windows Subsystem for Linux 2) and Ubuntu 24.04 (systemd enabled). It bundles a prebuilt browser interface (zero Node.js required on install) and 10 offline, standard-library starter apps (`audience-lab`, `decision-log`, `expense-ledger`, `handoff-book`, `incident-postmortem`, `lesson-prep`, `meeting-notes`, `reading-queue`, `recall-practice`, `renewal-calendar`) usable without an AI account. New in `0.1.0-alpha.36`: an always-visible Composer model/reasoning/Auto pill synced live with the orchestration bar and Coding provider settings, a cached grouped model dropdown (`GET /v1/provider/models`) with Refresh and Custom ID, reasoning effort chips (`Auto`, `Low`, `Med`, `High`, `XHigh`, `Max`) wired to CLI flags where supported, a quota-safe `Auto` router (`opencode/deepseek-v4.1-flash-free` -> `agy/gemini-helium-low` -> `pi/default`; never silently picks paid Codex or Claude accounts), and the `agy` read-only chat fix with clearer error classifications. All 6 coding CLIs (`opencode`, `codex`, `claude`, `agy`, `pi`, `gemini`) stay inside `--unshare-net` / `--network none` with allowlisted egress, `/dev/null` secret masking, Landlock plus seccomp `io_uring` blocking, live kernel/bubblewrap self-checks, and staged edit proposals with risk-tier badges.
Download guide and checksum verification: https://lennertvhoy.github.io/StatePort-Site/download/
Status note (draft, never posted): unsigned prerelease `v0.1.0-alpha.36` (source `d51cecef598a728934c021525d8059066cfbd512`, audited public snapshot `a4389ad1015ed74a22d4e764e07b9985bab74085`) at https://github.com/lennertvhoy/StatePort-Site/releases/tag/v0.1.0-alpha.36 (`SHA256SUMS`: https://github.com/lennertvhoy/StatePort-Site/releases/download/v0.1.0-alpha.36/SHA256SUMS). The archived Alpha.26 one-line installer (`download/install.sh`, SHA-256 `a1cd19571745631b3537c9458f1338c8231984870556fc34e3c5973bf16ecc5a`) installs only `0.1.0-alpha.26`, not `v0.1.0-alpha.36`.

Earlier releases (`0.1.0-alpha.35`, `Layer 9 Preview 1.1`, `Layer 9 Preview 1`, and signed `0.1.0-alpha.26`) stay archived for history. Physical 16 GB Windows 11 PC testing, cold reboot survival on `0.1.0-alpha.36`, blind 5-user usability testing, and independent security review remain open (alongside known `0.1.0-alpha.36` quirks: `agy` `/dev/ptmx` `EACCES` fallback to read-only file lookup, ~1 s Composer pill lag on `Auto` toggle, transcript ordering quirk for historical cancelled/error replies, and 10 curated `opencode` models). Release status: https://lennertvhoy.github.io/StatePort-Site/releases/

Verify downloads before extracting:
- Linux: `sha256sum --check SHA256SUMS --ignore-missing`
- Windows PowerShell: `Get-FileHash -Algorithm SHA256 .\StatePort-0.1.0-alpha.36-Windows.zip`

Bugs and feedback: https://github.com/lennertvhoy/StatePort-Site/issues
Private security reports: https://github.com/lennertvhoy/StatePort-Site/security/advisories/new

---

# Eerste reactie (NL) — ontwerp voor 0.1.0-alpha.36

StatePort (een open-source lokale browserapp die AI-ondersteund werk in gewone bestanden op je eigen computer bewaart): https://lennertvhoy.github.io/StatePort-Site/ [EN]

Liever meteen aan de slag met de losse sjablonen, zonder StatePort of WSL te installeren? Kloon ze rechtstreeks op GitHub:
- ProjectState: https://github.com/lennertvhoy/ProjectState_Template [EN]
- StudyState: https://github.com/lennertvhoy/StudyState_Template [EN]

StatePort 0.1.0-alpha.36 richt zich op Linux x86-64 en Windows 11 x64 met WSL2 (Windows Subsystem for Linux 2) en Ubuntu 24.04 (met systemd actief). De release bevat een vooraf gebouwde browserinterface (zonder Node.js bij de installatie) en 10 offline starters (`audience-lab`, `decision-log`, `expense-ledger`, `handoff-book`, `incident-postmortem`, `lesson-prep`, `meeting-notes`, `reading-queue`, `recall-practice`, `renewal-calendar`) die werken zonder AI-account. Nieuw in `0.1.0-alpha.36`: een altijd zichtbare model-, denkdiepte- en Auto-knop in het invoerveld die live meeloopt met de balk bovenaan en de providerinstellingen, een gecachete gegroepeerde modellijst (`GET /v1/provider/models`) met vernieuwknop en eigen model-ID, denkdieptekeuzes (`Auto`, `Low`, `Med`, `High`, `XHigh`, `Max`) gekoppeld aan CLI-vlaggen waar ondersteund, een quotaveilige `Auto`-router (`opencode/deepseek-v4.1-flash-free` -> `agy/gemini-helium-low` -> `pi/default`; kiest nooit stilzwijgend betaalde Codex- of Claude-accounts), en een herstelde alleen-lezen chat voor `agy` met duidelijkere foutmeldingen. Alle 6 command-line AI-tools (`opencode`, `codex`, `claude`, `agy`, `pi`, `gemini`) blijven draaien met netwerkisolatie (`--unshare-net` / `--network none`), afscherming van geheime bestanden met `/dev/null`, Landlock plus een seccomp-blokkade op `io_uring`, live controle van kernel en bubblewrap, en wijzigingsvoorstellen met risicolabels.
Downloadgids en controle van de checksums: https://lennertvhoy.github.io/StatePort-Site/download/ [EN]
Opmerking (ontwerp, niet geplaatst): niet-ondertekende prerelease `v0.1.0-alpha.36` (bron `d51cecef598a728934c021525d8059066cfbd512`, gecontroleerde publieke momentopname `a4389ad1015ed74a22d4e764e07b9985bab74085`) via https://github.com/lennertvhoy/StatePort-Site/releases/tag/v0.1.0-alpha.36 [EN] (`SHA256SUMS`: https://github.com/lennertvhoy/StatePort-Site/releases/download/v0.1.0-alpha.36/SHA256SUMS [EN]). De gearchiveerde Alpha.26-installer (`download/install.sh`, SHA-256 `a1cd19571745631b3537c9458f1338c8231984870556fc34e3c5973bf16ecc5a`) installeert enkel `0.1.0-alpha.26`, niet `v0.1.0-alpha.36`.

Oudere versies (`0.1.0-alpha.35`, `Layer 9 Preview 1.1`, `Layer 9 Preview 1` en het gesigneerde `0.1.0-alpha.26`) blijven bewaard als archief. Testen op een fysieke Windows 11-pc van 16 GB, een koude herstart op `0.1.0-alpha.36`, een blinde test met 5 gebruikers en een onafhankelijke veiligheidsanalyse staan nog open (samen met deze bekende punten in `0.1.0-alpha.36`: terugval van `agy` naar alleen-lezen bestandslookup bij `/dev/ptmx` `EACCES`, ongeveer 1 seconde vertraging op de modelknop bij omschakelen naar `Auto`, een afwijking in de volgorde van oude geannuleerde of mislukte antwoorden, en 10 geselecteerde modellen bij `opencode`). Volledig overzicht: https://lennertvhoy.github.io/StatePort-Site/releases/ [EN]

Controleer downloads eerst voor je ze uitpakt:
- Linux: `sha256sum --check SHA256SUMS --ignore-missing`
- Windows PowerShell: `Get-FileHash -Algorithm SHA256 .\StatePort-0.1.0-alpha.36-Windows.zip`

Fouten en suggesties: https://github.com/lennertvhoy/StatePort-Site/issues [EN]
Beveiligingsproblemen privé melden: https://github.com/lennertvhoy/StatePort-Site/security/advisories/new [EN]
