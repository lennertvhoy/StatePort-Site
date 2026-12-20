# Layer 9 Preview 1.1 verification

StatePort runs small applications on one computer. These checks cover an unsigned preview for Linux x86-64 and Windows 11 x64 with Windows Subsystem for Linux 2 (WSL2) and Ubuntu 24.04. A browser displays the interface. All test records were invented for the checks.

## Resource measurements

With eight apps listed in Edge, the four Preview 1.1 service processes in Ubuntu used 0.44 seconds of processor time over 45 seconds, about 1% of one core. At the end of that sample they used 148 MiB of proportional memory, which counts shared memory in proportion to each process’s share. This excludes the browser, the operating systems and optional jobs. Two browser observations recorded three requests in 52 seconds and 14 in 48 seconds. Windows and Ubuntu updates were running during testing.

## Clean Windows installation

The Windows package was also installed on a new Windows 11 Pro 25H2 virtual machine with four virtual processors and 6 GiB of memory. WSL2 and Ubuntu 24.04 were present. Neither StatePort nor bubblewrap was installed. The launcher installed the missing package, Node.js and uv, then started the application. Setup reached a successful health check in 230 seconds in this test. Network speed and other activity affect that time.

Edge saved a change in each starter. The test controller disconnected while checking the fourth change. After reconnecting, the check confirmed the saved result in the original application without repeating the change. A second interruption occurred during the copy checks. The resumed controller verified four new copies and a single install for a double click. A second installation running Linux received all four saved records. After a Windows restart, the test ran Start-StatePort.cmd, reopened the original and additional copies, and verified the transferred data again. The automated test used sample data and launched Edge separately.

## Windows upgrade

On a Windows 11 Pro 25H2 virtual machine with four virtual processors and 6 GiB of memory, the original Preview 1 launcher started StatePort on a custom port, 22660. A later status check wrongly contacted the default port, 21780. The updated launcher detected the saved port. It started the application, checked the correct service and stopped cleanly. An explicit request for a different port produced an explanation. The upgrade also kept port 22660.

In a separate profile on the default port, Microsoft Edge reopened all four starters and four additional copies after the update. Checks compared the original folders before and after creating the additional copies. A separate Linux installation received each starter’s saved data. After upgrading both installations, all four records still matched. The comparison used the values in the saved files. Formatting differed.

## Linux

The [installation commands](../../docs/layer9-preview.html#install-linux) ran with just the Linux ZIP and the release checksum list in a fresh directory. A damaged copy failed before extraction. The clean copy started, stopped and reopened. Running the diagnostic command on a stopped profile left it stopped.

A browser installed all four starters, saved a change in each and opened each one again. Separate copies had distinct receipts and preserved the original files. The check covered cancelling, delayed replies and rapid double clicks. The copies reopened after a service restart.

An application with 106 receipts returned pages of 50, 50 and 6 entries. Searching by the first receipt’s identifier found exactly that record after loading both older pages. The test passed before and after restart at browser widths of 320, 390 and 1366 pixels.

## Scope

These observations do not establish physical Windows compatibility, an automatic restart after losing power, a hardware minimum, an independent security audit or human acceptance. For the earlier Windows restart and memory measurements, see the [release status page](../../releases/#layer9-test). The signed Alpha.26 release remains separate.

## Files

Both ZIPs contain the same single-commit Git source snapshot at `da091959c15e5c6542aabde2ea1ca76caf36b005`. The [release page](https://github.com/lennertvhoy/StatePort-Site/releases/tag/layer9-preview-1.1) also offers the application source bundle separately. These SHA-256 fingerprints check file integrity. This release has no publisher signature.

```text
022e426b02944efe635becb97d8c830e658407858ecaea6a98677bf33d572e93  StatePort-Layer9-Linux.zip
b118f40d8665a0a280c1e30b7dc037e01b6d7e8c3c02c71900c1a0f4af85fe39  StatePort-Layer9-Source.bundle
7d2f35abb3e072f59eb7d5da0da11a8db883985086f89207ad5c75febd732781  StatePort-Layer9-Windows.zip
```
