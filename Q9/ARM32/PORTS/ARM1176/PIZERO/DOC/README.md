# Q9 for the Raspberry Pi Zero

German version: [README_de.md](README_de.md)

Q9 is a small real-time multitasking system. This distribution starts it
natively on an original Raspberry Pi Zero or Zero W (ARM1176) from an SD card:
no Linux runs underneath. The port is by Boisy Pitre (`Q9-OS/kernel/ports/arm32`).

## Contents

| Part | Files |
|---|---|
| Boot | `q9zero.img` (loaded by the Pi firmware at `0x8000`), `q9boot` (kernel and startup modules), `config.txt` (firmware settings) |
| MIN layer | `startup`, `CMDS` (commands), `SCRIPTS` (window procedures), `SYS` (fonts, cursors) |
| Emulator | `run.sh` (Pi Zero model of Q9-Flux, add-on package `flux`) |
| Checks | `SHA256SUMS`, `BUILD.txt` (version and source commits) |

The MIN layer has the usual tools but no compiler.

## What you need

- Raspberry Pi Zero or Zero W, HDMI display, power supply
- an SD card (SDHC)
- the Raspberry Pi firmware: `bootcode.bin`, `start.elf`, `fixup.dat` from a
  Raspberry Pi OS boot partition (on a Zero W also `overlays/disable-bt.dtbo`)
- for the console: a USB serial adapter on GPIO14/15 (115200 8N1) or the USB
  data port (USB CDC); for WinMan: a micro-USB OTG adapter with a hub, USB
  keyboard and mouse

Installation: [INSTALL.md](INSTALL.md). Without hardware, `run.sh` starts the
distribution in the emulator (Q9-Flux add-on package `flux` in `EMU/` or in
`$Q9SDK/DEVTOOLS/<host>/BIN`): the shell on the terminal, WinMan in a window.
