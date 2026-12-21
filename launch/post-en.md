# LinkedIn post, English (draft for 0.1.0-alpha.34)

> Draft only (never posted). `v0.1.0-alpha.34` is an unsigned GitHub Release prerelease (`https://github.com/lennertvhoy/StatePort-Site/releases/tag/v0.1.0-alpha.34`, source `49911dac`, audited public snapshot `6126fb5d63b3b80edb7428f6452c93806cb73c7a`). Attach `launch/demo/stateport-demo-19s.mp4` (19 s, earlier development build, no install shown). Best time: Tue-Thu 08:00-10:00 Brussels.

---

I kept losing work when an AI chat ended: the plan, the decisions, and the reasons behind them lived inside one chat window and disappeared when I switched tools.

So I built StatePort, an open-source local browser app that keeps AI-assisted work in plain files on your own computer. Every proposed change waits for your approval, and each applied change writes a receipt on disk so a new session can pick up from what was actually saved.

With 0.1.0-alpha.34, StatePort ships as one unified app with a prebuilt browser interface (no Node.js needed on install) and 10 offline starter apps bundled right in, from project handoffs and decision logs to meeting notes and recall practice. When you connect a supported command-line AI tool, you can switch between 6 harnesses inline and control whether the tool sees your workspace as none, read-only (the default), or a staged edit copy. It targets Linux x86-64 and Windows 11 x64 with WSL2 (Windows Subsystem for Linux 2) and Ubuntu 24.04. If you only want plain files in your own editor without WSL, the standalone ProjectState and StudyState templates work directly on Windows, macOS, and Linux.

It is still an early, unsigned alpha. A physical 16 GB Windows 11 PC has not been tested yet, cold reboot survival on 0.1.0-alpha.34 is unverified, and blind user testing and an independent security review remain open. Several isolation items are also still open: command-line tools using bubblewrap or Podman share host networking today, secret masking in mounted workspaces and live apply for staged edits are not finished yet, and per-conversation turn snapshots remain planned. Please use test data only.

Release notes, download options, and known limits:
https://lennertvhoy.github.io/StatePort-Site/
