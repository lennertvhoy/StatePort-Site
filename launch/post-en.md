# LinkedIn post, English (draft for 0.1.0-alpha.35)

> Draft only (never posted). `v0.1.0-alpha.35` is an unsigned GitHub Release prerelease (`https://github.com/lennertvhoy/StatePort-Site/releases/tag/v0.1.0-alpha.35`, source `e53f778045d9a9bc084c09a7fa4e05a7484ea306`, audited public snapshot `12b9ffc0faf06d02ea66e91d3deffc80ea503fb6`). Attach `launch/demo/stateport-demo-19s.mp4` (19 s, earlier development build, no install shown). Best time: Tue-Thu 08:00-10:00 Brussels.

---

I kept losing work when an AI chat ended: the plan, the decisions, and the reasons behind them lived inside one chat window and disappeared when I switched tools.

So I built StatePort, an open-source local browser app that keeps AI-assisted work in plain files on your own computer. Every proposed change waits for your approval, and each applied change writes a receipt on disk so a new session can pick up from what was actually saved.

With 0.1.0-alpha.35, all 6 supported command-line AI tools (`opencode`, `codex`, `claude`, `agy`, `pi`, and `gemini`) now run with network isolation enabled (`--unshare-net` in bubblewrap or `--network none` in Podman) behind an allowlisted egress relay, with Landlock filesystem rules and an `io_uring` seccomp block. Secret files are masked with `/dev/null`, hardlinks are rejected, and staged edits now turn into reviewable file-change proposals with risk-tier badges. A live kernel check reports bubblewrap and kernel patch levels right in the cockpit header. StatePort still ships with a prebuilt browser interface (no Node.js needed on install) and 10 offline starter apps bundled in. It targets Linux x86-64 and Windows 11 x64 with WSL2 (Windows Subsystem for Linux 2) and Ubuntu 24.04. If you only want plain files in your own editor without WSL, the standalone ProjectState and StudyState templates work directly on Windows, macOS, and Linux.

It is still an early, unsigned alpha. A physical 16 GB Windows 11 PC has not been tested yet, cold reboot survival on 0.1.0-alpha.35 is unverified, and blind user testing and an independent security review remain open. Byte-range read verification still requires tool or MCP (Model Context Protocol) wrappers because Landlock logs denials rather than full-file reads, and per-conversation turn snapshots remain planned. Please use test data only.

Release notes, download options, and known limits:
https://lennertvhoy.github.io/StatePort-Site/
