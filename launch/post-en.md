# LinkedIn post, English (draft for 0.1.0-alpha.36)

> Draft only (never posted). `v0.1.0-alpha.36` is an unsigned GitHub Release prerelease (`https://github.com/lennertvhoy/StatePort-Site/releases/tag/v0.1.0-alpha.36`, source `d51cecef598a728934c021525d8059066cfbd512`, audited public snapshot `a4389ad1015ed74a22d4e764e07b9985bab74085`). Attach `launch/demo/stateport-demo-19s.mp4` (19 s, earlier development build, no install shown). Best time: Tue-Thu 08:00-10:00 Brussels.

---

I kept losing work when an AI chat ended: the plan, the decisions, and the reasons behind them lived inside one chat window and disappeared when I switched tools.

So I built StatePort, an open-source local browser app that keeps AI-assisted work in plain files on your own computer. Every proposed change waits for your approval, and each applied change writes a receipt on disk so a new session can pick up from what was actually saved.

With 0.1.0-alpha.36, switching models right where you type finally works across all 6 supported command-line AI tools (`opencode`, `codex`, `claude`, `agy`, `pi`, and `gemini`). The composer now shows an always-visible model, reasoning effort, and Auto pill synced live with the top bar and provider settings. A cached grouped model list loads straight from each CLI with a Refresh button and a Custom ID toggle, reasoning effort chips (`Auto`, `Low`, `Med`, `High`, `XHigh`, `Max`) map to CLI flags where supported, and the quota-safe `Auto` router (`opencode/deepseek-v4.1-flash-free` to `agy/gemini-helium-low` to `pi/default`) never silently falls back to paid Codex or Claude accounts. This release also fixes read-only chat in `agy` with explicit read allow-rules and clearer error labels. Underneath, all 6 CLIs stay network-isolated (`--unshare-net` in bubblewrap or `--network none` in Podman) with Landlock rules, seccomp `io_uring` blocking, `/dev/null` secret masking, and staged edit proposals. StatePort still ships with a prebuilt browser interface (no Node.js needed on install) and 10 offline starter apps, targeting Linux x86-64 and Windows 11 x64 with WSL2 (Windows Subsystem for Linux 2) and Ubuntu 24.04. Standalone ProjectState and StudyState templates work directly on Windows, macOS, and Linux without WSL.

It is still an early, unsigned alpha. A physical 16 GB Windows 11 PC has not been tested yet, cold reboot survival on 0.1.0-alpha.36 is unverified, and blind user testing and an independent security review remain open. Known quirks in this build include `agy` falling back to read-only file lookup on `/dev/ptmx` `EACCES`, a brief ~1 s pill lag when toggling `Auto`, a transcript ordering quirk for older cancelled or error replies, and 10 curated models listed for `opencode`. Please use test data only.

Release notes, download options, and known limits:
https://lennertvhoy.github.io/StatePort-Site/
