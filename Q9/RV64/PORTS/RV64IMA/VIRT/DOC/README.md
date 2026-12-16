# Q9 RV64 in QEMU (VIRT)

German version: [README_de.md](README_de.md)

Q9 is a small real-time multitasking system. This distribution runs Q9 on a
64-bit RISC-V machine in QEMU on a Mac or Linux computer; `/dd` is an ordinary
folder on that computer, served by a DriveWire server.

| Part | Files |
|---|---|
| Boot | `q9riscv64.elf` (loader, kernel and boot modules) |
| Start | `run.sh` |
| MIN layer | `CMDS` (commands) |
| Checks | `SHA256SUMS`, `BUILD.txt` (version and source commits) |

The unpacked ZIP file is `/dd` itself; later layers (`SDK`) unpack into the same
folder. There is no compiler for Q9 RV64 yet, so there is no `DEV` layer.

## What you need

- `qemu-system-riscv64` (e.g. `brew install qemu`, `apt install qemu-system-misc`)
- the add-on package `q9-drivewire-<host>-<version>.zip` (DriveWire server)

Installation and start: [INSTALL.md](INSTALL.md). Source code: clone the
`Q9SDK` repository with `git clone --recurse-submodules`.
