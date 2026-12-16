# Q9 ARM64 in QEMU (VIRT)

German version: [README_de.md](README_de.md)

Q9 is a small real-time multitasking system. This distribution runs Q9 ARM64 in
QEMU on a Mac or Linux computer, with `/dd` as an ordinary folder on
that computer.

## Contents

| Part | Files |
|---|---|
| Boot | `q9boot.elf` (loader, kernel and system modules) |
| Start | `run.sh` |
| MIN layer | `init.mod`, `CMDS` (commands), `SCRIPTS` (procedures) |
| Checks | `SHA256SUMS`, `BUILD.txt` (version and source commits) |

The unpacked ZIP file is `/dd` itself. The `DEV` layer
(`q9-arm64-dev-<version>.zip`, compiler, libraries, headers) and the `SDK`
layer (`q9-sdk-<version>.zip`, sources) unpack into the same folder.

## What you need

The add-on package `q9-flux-<host>-<version>.zip` for your computer: QEMU with
the Q9 device for host folders and the launcher `flux-q9-arm64`. A QEMU from a
package manager lacks that device.

Installation and start: [INSTALL.md](INSTALL.md).

## Source code

Clone the SDK: `git clone --recurse-submodules` of the `Q9SDK` repository, or
add the `SDK` layer to this folder.
