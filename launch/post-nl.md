# LinkedIn-post, Nederlands (ontwerp voor 0.1.0-alpha.34)

> Enkel een ontwerp (nog niet geplaatst). `v0.1.0-alpha.34` is een niet-ondertekende prerelease op GitHub (`https://github.com/lennertvhoy/StatePort-Site/releases/tag/v0.1.0-alpha.34`, bron `49911dac`, gecontroleerde publieke momentopname `6126fb5d63b3b80edb7428f6452c93806cb73c7a`). Voeg `launch/demo/stateport-demo-19s.mp4` toe (19 s, eerdere ontwikkelversie, zonder installatie). Beste moment: di-do tussen 08:00 en 10:00.

---

Zodra een AI-chat stopt, raakte ik steeds hetzelfde kwijt: het plan, de keuzes die we maakten en waarom. Alles zat in één chatvenster, en wanneer ik van tool wisselde, moest ik opnieuw beginnen.

Daarom bouw ik StatePort: een open-source browserapp die lokaal draait en AI-ondersteund werk in gewone bestanden op je eigen computer bewaart. Elke voorgestelde wijziging wacht op jouw goedkeuring, en na afloop staat er op schijf precies wat er is aangepast. Een nieuwe sessie gaat dus gewoon verder vanaf wat er effectief bewaard is.

Vanaf 0.1.0-alpha.34 komt StatePort als één app met een vooraf gebouwde browserinterface (zonder Node.js bij de installatie) en 10 meegeleverde starters die offline werken zonder AI-account, onder meer voor projectoverdracht, beslissingslogboeken, vergadernotities en herhalingsoefeningen. Koppel je zelf een ondersteunde command-line AI-tool, dan wissel je in het gesprek tussen 6 tools en kies je of de werkmap niet, alleen-lezen (de standaard) of als aparte proefkopie wordt aangekoppeld. De app draait op Linux x86-64 en op Windows 11 x64 via WSL2 (Windows Subsystem for Linux 2) met Ubuntu 24.04. Wil je liever gewoon bestanden in je eigen editor gebruiken zonder WSL, dan werken de losse ProjectState- en StudyState-sjablonen rechtstreeks op Windows, macOS en Linux.

Het blijft wel vroege, niet-ondertekende alfasoftware. Een fysieke Windows 11-pc van 16 GB is nog niet getest, een koude herstart op 0.1.0-alpha.34 is nog niet nagekeken en een blinde gebruikerstest plus onafhankelijke veiligheidsanalyse staan nog open. Ook enkele isolatiestappen zijn nog niet klaar: externe AI-tools in bubblewrap of Podman delen vandaag nog het netwerk van je computer, het afschermen van geheimen in aangekoppelde mappen en het rechtstreeks toepassen van proefbewerkingen zijn nog niet afgewerkt, en momentopnames per gespreksbeurt staan nog gepland. Gebruik er dus alleen testdata in.

Overzicht, downloads en bekende beperkingen vind je hier:
https://lennertvhoy.github.io/StatePort-Site/
