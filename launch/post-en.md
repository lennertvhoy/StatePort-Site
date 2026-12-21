# LinkedIn post, English (draft for 0.1.0-alpha.28)

> Draft only (never posted). `v0.1.0-alpha.28` is live as an unsigned GitHub Release prerelease (`https://github.com/lennertvhoy/StatePort-Site/releases/tag/v0.1.0-alpha.28`). Attach `launch/demo/stateport-demo-19s.mp4` (19 s, earlier development build, no install shown). Best time: Tue-Thu 08:00-10:00 Brussels.

---

I kept losing work when an AI chat ended: the plan, the decisions, and the reasons behind them lived inside one chat window and disappeared when I switched tools.

So I built StatePort, an open-source local browser app that keeps AI-assisted work in plain files on your own computer. Every proposed change waits for your approval, and each applied change writes a receipt on disk so a new session can pick up from what was actually saved.

With 0.1.0-alpha.28, StatePort is now one unified product with one interface instead of separate preview and alpha tracks. It targets Linux x86-64 and Windows 11 x64 with WSL2 (Windows Subsystem for Linux 2) and Ubuntu 24.04. The four bundled starter apps work offline without an AI account. If you only want plain files in your own editor without WSL, the standalone ProjectState and StudyState templates work directly on Windows, macOS, and Linux.

It is still an early alpha. Virtual-machine tests covered the four starters, receipt search across older pages, and state transfer between Windows and Linux. A physical 16 GB Windows 11 PC has not been tested yet, cold reboot survival on 0.1.0-alpha.28 is unverified, and manual sign-off remains open. Please use test data only.

Release notes, download options, and known limits:
https://lennertvhoy.github.io/StatePort-Site/
