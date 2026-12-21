# LinkedIn-post, Nederlands (ontwerp voor 0.1.0-alpha.28)

> Enkel een ontwerp (nog niet geplaatst). `v0.1.0-alpha.28` staat live als niet-ondertekende prerelease op GitHub (`https://github.com/lennertvhoy/StatePort-Site/releases/tag/v0.1.0-alpha.28`). Voeg `launch/demo/stateport-demo-19s.mp4` toe (19 s, eerdere ontwikkelversie, zonder installatie). Beste moment: di-do tussen 08:00 en 10:00.

---

Zodra een AI-chat stopt, raakte ik steeds hetzelfde kwijt: het plan, de keuzes die we maakten en waarom. Alles zat in één chatvenster, en wanneer ik van tool wisselde, moest ik opnieuw beginnen.

Daarom bouw ik StatePort: een open-source browserapp die lokaal draait en AI-ondersteund werk in gewone bestanden op je eigen computer bewaart. Elke voorgestelde wijziging wacht op jouw goedkeuring, en na afloop staat er op schijf precies wat er is aangepast. Een nieuwe sessie gaat dus gewoon verder vanaf wat er effectief bewaard is.

Vanaf 0.1.0-alpha.28 is StatePort opnieuw één product met één interface, in plaats van losse preview- en alfaversies naast elkaar. De app draait op Linux x86-64 en op Windows 11 x64 via WSL2 (Windows Subsystem for Linux 2) met Ubuntu 24.04. De vier meegeleverde starters werken offline en zonder AI-account. Wil je liever gewoon bestanden in je eigen editor gebruiken zonder WSL, dan werken de losse ProjectState- en StudyState-sjablonen rechtstreeks op Windows, macOS en Linux.

Het blijft wel vroege alfasoftware. In virtuele machines zijn de vier starters, het doorzoeken van oudere wijzigingsrecords en het overzetten van gegevens tussen Windows en Linux getest. Een fysieke Windows 11-pc van 16 GB is nog niet getest, een koude herstart op 0.1.0-alpha.28 is nog niet geverifieerd en de uiteindelijke aanvaarding staat nog open. Gebruik er dus alleen testdata in.

Overzicht, downloads en bekende beperkingen vind je hier:
https://lennertvhoy.github.io/StatePort-Site/
