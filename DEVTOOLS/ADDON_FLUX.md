# Add-on package flux

German version: [ADDON_FLUX_de.md](ADDON_FLUX_de.md)

The emulators the Q9 project builds itself, for one development system (host):

| File | Purpose |
|---|---|
| `qemu-system-aarch64` | QEMU with the Q9 device models (e.g. `q9-dhf`: `/dd` as a host folder) |
| `flux-q9-arm64` | launcher for the port `ARM64/VIRT`; uses the QEMU beside it |
| `flux-pi400` | launcher for QEMU's Raspberry Pi 4B machine |
| `q9.exe` | Q9-Flux-68k, emulator of the 68030 board CB030 |
| `REQUIRES.txt` | Homebrew packages the programs need |
| `BUILD.txt`, `SHA256SUMS` | version, sources, checksums |

## Install

1. Install the Homebrew packages named in `REQUIRES.txt`.
2. Either unpack the ZIP file into the folder `EMU` of a distribution, or install it
   for the whole SDK with `qmake install` in `$Q9SDK/DEVTOOLS` (copies the programs to
   `$Q9SDK/DEVTOOLS/<host>/BIN`). The start scripts `run.sh` of the distributions look
   in both places.

The programs are built for one host (e.g. macOS on Apple silicon) and link the
Homebrew libraries; a self-contained package is planned.

Build: `qmake flux` in `$Q9SDK/DEVTOOLS`.
