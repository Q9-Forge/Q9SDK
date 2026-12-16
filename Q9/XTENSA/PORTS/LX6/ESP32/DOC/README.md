# Q9 for the ESP32 (XTENSA ESP32)

German version: [README_de.md](README_de.md)

Q9 is a small real-time multitasking system. This distribution runs Q9 on the
original ESP32 (Xtensa LX6, 4 MiB flash), in the QEMU of Espressif or on a board.
`/dd` is an RBF volume inside the flash.

| Part | Files |
|---|---|
| Boot | `q9esp32-base.bin` (flash image without volume), `Q9Boot` (kernel and boot modules) |
| Flash | `q9esp32-flash.bin` (4 MiB: loader, kernel, RBF volume with `Q9Boot` and the MIN layer) |
| Start | `run.sh` |
| MIN layer | `CMDS` (commands), `SYS/startup` |
| Checks | `SHA256SUMS`, `BUILD.txt` (version and source commits) |

There is no compiler on the ESP32, so there is no `DEV` layer.

## What you need

The QEMU of Espressif (`qemu-system-xtensa` with the machine `esp32`, from the
releases of github.com/espressif/qemu); a stock QEMU lacks the machine.

Installation and start: [INSTALL.md](INSTALL.md). Source code: clone the
`Q9SDK` repository with `git clone --recurse-submodules`.
