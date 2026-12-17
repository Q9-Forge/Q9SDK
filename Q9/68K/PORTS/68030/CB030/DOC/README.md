# Q9 for the CB030 (68K CB030)

German version: [README_de.md](README_de.md)

Q9 is a small real-time multitasking system. This distribution runs Q9 on the CB030, a
single-board computer with an MC68030 by Bill Shen; for now it is started in Q9-Flux-68k
(`q9.exe`), the emulator of the board, on a Mac.

| Part | Files |
|---|---|
| Boot ROM | `q9rom.bin` (512 KB: start code of Q9-Boot, then kernel and boot modules) |
| Disk | `disk.img` (CompactFlash, RBF with 512-byte sectors and the MIN layer, 32 MiB) |
| Start | `run.sh` |
| MIN layer | `CMDS` (commands, no compiler), `SYS` (startup, password, motd, errmsg, manual pages) |
| Checks | `SHA256SUMS`, `BUILD.txt` (version and source commits) |

The ROM holds no Microware code: its start code is Q9-Boot `src/boot/cb030_rom.a`, built with
the QCC tool chain. `CMDS` and `SYS` are also unpacked as files, so later layers can be added and
a new `disk.img` can be written with the tool `rbf` of Q9-Tools. The `DEV` layer (the native
compiler) is not part of this distribution yet.

## What you need

`q9.exe` from the add-on package `flux` (unpack it into `EMU/`, or `qmake flux` and
`qmake install` in `$Q9SDK/DEVTOOLS`).

Installation and start: [INSTALL.md](INSTALL.md). Source code: clone the `Q9SDK` repository
with `git clone --recurse-submodules`.
