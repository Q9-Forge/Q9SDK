# Q9 for PCs (X86 PC)

German version: [README_de.md](README_de.md)

Q9 is a small real-time multitasking system. This distribution runs Q9 on a PC
with a legacy BIOS and an x86 CPU from the 80386 on; for now it is started in
QEMU (machine `pc`) on a Mac or Linux computer.

| Part | Files |
|---|---|
| Boot | `q9boot.elf` (Multiboot loader), `q9boot` (kernel and boot modules) |
| Disk | `disk.img` (RBF disk with `q9boot` and the MIN layer, 16 MiB) |
| Start | `run.sh` |
| MIN layer | `CMDS` (commands), `SYS` (startup, password, motd) |
| Checks | `SHA256SUMS`, `BUILD.txt` (version and source commits) |

`CMDS` and `SYS` are also unpacked as files, so later layers can be added and a
new `disk.img` can be written with the tool `rbf` of Q9-Tools. There is no
compiler for Q9 x86 yet, so there is no `DEV` layer.

## What you need

`qemu-system-i386` (e.g. `brew install qemu`, `apt install qemu-system-x86`).

Installation and start: [INSTALL.md](INSTALL.md). Source code: clone the
`Q9SDK` repository with `git clone --recurse-submodules`.
