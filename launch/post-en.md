# LinkedIn post, English (Alpha.26)

> Attach `launch/demo/stateport-demo-19s.mp4` (19 s, real product UI, no install shown). Put the install link in the first comment too. Best time: Tue-Thu 08:00-10:00 Brussels.

---

I kept losing work when an AI chat ended: the plan, the decisions, and the reasons behind them lived in a chat window and then disappeared.

So I'm building StatePort. Your project or study plan stays in plain files on your own computer, every proposed change waits for your approval, and each approved change leaves a receipt on disk. A new session picks up from what is actually saved.

In Alpha.26, approved changes in the built-in study sample survive both a service restart and a full WSL restart on Windows 11 (Ubuntu 24.04), and you can import templates from GitHub, back them up, and restore or uninstall cleanly.

It is still an early alpha. The install and core workflows were measured in a local Windows 11 VM rather than bare metal; live agent actions, chat, upgrades from Alpha.24, and full Windows reboot survival have not been measured on Alpha.26 yet. Please use test data only.

If you run Windows 11 with WSL2 and want to test the one-line install, release notes and known limits are here:
https://lennertvhoy.github.io/StatePort-Site/
