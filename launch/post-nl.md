# LinkedIn-post, Nederlands (ontwerp voor 0.1.0-alpha.35)

> Enkel een ontwerp (nog niet geplaatst). `v0.1.0-alpha.35` is een niet-ondertekende prerelease op GitHub (`https://github.com/lennertvhoy/StatePort-Site/releases/tag/v0.1.0-alpha.35`, bron `e53f778045d9a9bc084c09a7fa4e05a7484ea306`, gecontroleerde publieke momentopname `12b9ffc0faf06d02ea66e91d3deffc80ea503fb6`). Voeg `launch/demo/stateport-demo-19s.mp4` toe (19 s, eerdere ontwikkelversie, zonder installatie). Beste moment: di-do tussen 08:00 en 10:00.

---

Zodra een AI-chat stopt, raakte ik steeds hetzelfde kwijt: het plan, de keuzes die we maakten en waarom. Alles zat in één chatvenster, en wanneer ik van tool wisselde, moest ik opnieuw beginnen.

Daarom bouw ik StatePort: een open-source browserapp die lokaal draait en AI-ondersteund werk in gewone bestanden op je eigen computer bewaart. Elke voorgestelde wijziging wacht op jouw goedkeuring, en na afloop staat er op schijf precies wat er is aangepast. Een nieuwe sessie gaat dus gewoon verder vanaf wat er effectief bewaard is.

Vanaf 0.1.0-alpha.35 draaien alle 6 ondersteunde command-line AI-tools (`opencode`, `codex`, `claude`, `agy`, `pi` en `gemini`) zonder rechtstreeks netwerk (`--unshare-net` in bubblewrap of `--network none` in Podman). Uitgaand verkeer gaat alleen nog via een lokale proxy met een toegelaten lijst, met extra Linux-beperkingen via Landlock en een blokkade voor `io_uring` via seccomp. Gevoelige bestanden worden afgeschermd met `/dev/null`, hardlinks worden geweigerd en bewerkingen in de proefkopie verschijnen nu als overzichtelijke wijzigingsvoorstellen met risicolabels. Bovenaan het scherm toont een live kernelcontrole meteen of bubblewrap en je Linux-kernel de nodige beveiligingspatches hebben. Verder blijft alles licht: een vooraf gebouwde browserinterface (zonder Node.js bij de installatie) en 10 meegeleverde starters die offline werken zonder AI-account. De app draait op Linux x86-64 en op Windows 11 x64 via WSL2 (Windows Subsystem for Linux 2) met Ubuntu 24.04. Wil je liever gewoon bestanden in je eigen editor gebruiken zonder WSL, dan werken de losse ProjectState- en StudyState-sjablonen rechtstreeks op Windows, macOS en Linux.

Het blijft wel vroege, niet-ondertekende alfasoftware. Een fysieke Windows 11-pc van 16 GB is nog niet getest, een koude herstart op 0.1.0-alpha.35 is nog niet nagekeken en een blinde gebruikerstest plus onafhankelijke veiligheidsanalyse staan nog open. Wie precies wil nagaan welke stukken van een bestand gelezen zijn, heeft nog extra tool- of MCP-wrappers (Model Context Protocol) nodig, want Landlock logt enkel geweigerde pogingen. Momentopnames per gespreksbeurt staan ook nog gepland. Gebruik er dus alleen testdata in.

Overzicht, downloads en bekende beperkingen vind je hier:
https://lennertvhoy.github.io/StatePort-Site/
