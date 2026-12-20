# Layer 9 Preview 1 verification

This unsigned release runs a local browser application. Its four starters use invented or empty data. The signed Windows Alpha.26 installer, its versioned files and its qualification status remain separate.

## Linux

A new private installation started on x86-64 Linux. The browser installed each pinned starter, saved one change and checked the result after reopening. A second installation of each starter produced a separate identity and receipt. The original files remained unchanged. A double click resulted in one install, and a delayed inspection did not replace the next selection.

## Windows

The test used Windows 11 Pro 25H2 as a virtual machine with four virtual processors and 6 GiB of memory. Inside Windows, Ubuntu 24.04 ran under Windows Subsystem for Linux 2 with systemd. The test installed the missing Ubuntu bubblewrap prerequisite before launching the package. The installer and browser checks ran from a Windows directory containing spaces.

Microsoft Edge inside Windows opened all four bundled apps. Independent reads of each saved data file in Ubuntu confirmed the changes. After closing StatePort and shutting down WSL, starting StatePort brought the data back. The four records remained after restarting Windows and reopening the app. A further installation updated the source to the packaged revision and the records were checked again.

These automated observations are specific to this virtual machine. They do not establish a hardware minimum, physical Windows qualification, independent security review or human acceptance.

## Files

Download the ZIP for your operating system and compare its SHA-256 fingerprint with the release checksum file. Both packages contain the same application source at Git commit `009676807aeec53137dd772a0ed06783ab41916e`. The Windows package adds the launchers and Ubuntu setup script.

```text
efb095d5cfa0348b4d0e2767c1b18ec528bdc89e635ad127ba777f46cc412974  StatePort-Layer9-Linux.zip
cb93791297e64a7ddc5343b283295bcdcff790a46ee160e10e0298cfc683f36e  StatePort-Layer9-Source.bundle
d3ee697091ba15e156d2f22864cb553629f947f3f29b786e648302243733ac02  StatePort-Layer9-Windows.zip
```
