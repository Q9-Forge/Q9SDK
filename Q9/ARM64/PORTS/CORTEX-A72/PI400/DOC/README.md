# Q9 for the Raspberry Pi 400

German version: [README_de.md](README_de.md)

Q9 is a small real-time multitasking system. This distribution starts it
natively on a Raspberry Pi 400 from an SD card: no Linux runs underneath.

## Contents

| Part | Files |
|---|---|
| Boot | `q9pi400.img` (loaded by the Pi firmware), `q9boot` (kernel and system modules), `tryboot.txt` (firmware settings), `install-tryboot.sh` |
| MIN layer | `startup`, `CMDS` (commands), `SCRIPTS` (procedures), `SYS` (fonts, cursors) |
| Checks | `SHA256SUMS`, `BUILD.txt` (version and source commits) |

The MIN layer has the usual tools but no compiler. The `DEV` layer
(`q9-arm64-dev-<version>.zip`, compiler, libraries, headers) and the `SDK` layer
(`q9-sdk-<version>.zip`, sources) unpack on top of it.

## What you need

- Raspberry Pi 400, HDMI display, power supply
- an SD card
- the Raspberry Pi firmware: an SD card with Raspberry Pi OS, or the files of
  its boot partition

Installation: [INSTALL.md](INSTALL.md).

## Source code

On a development computer clone the SDK:
`git clone --recurse-submodules` of the `Q9SDK` repository. On the Pi add the
`SDK` layer to this distribution; with `DEV` the sources then build natively.
