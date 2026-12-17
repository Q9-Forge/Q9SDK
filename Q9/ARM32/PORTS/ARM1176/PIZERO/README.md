# BSP PIZERO (ARM32, ARM1176)

German version: [README_de.md](README_de.md)

Board support package of the original Raspberry Pi Zero and Zero W (see
`DOC/05_ports.md`). It holds no source code: `q9makefile` describes the machine
(`PORT_*`) and builds the distribution from `SRC/Q9-OS` (`kernel/ports/arm32`,
the ARM32 port of Boisy Pitre) and `SRC/Q9-Tools` (commands, `fat`).

## Build

```sh
. $Q9SDK/q9env.sh          # or export Q9SDK=/path/to/Q9SDK
cd $Q9SDK/Q9/ARM32/PORTS/ARM1176/PIZERO
qmake                      # list of targets
qmake all                  # distribution and ZIP file
```

Needs the Arm GNU Toolchain (`arm-none-eabi-gcc` with newlib:
`brew install --cask gcc-arm-embedded`; the Homebrew formula `arm-none-eabi-gcc`
lacks newlib), `python3` and `zip`. The first build fetches TinyUSB at the
revision in `driver/usb/bcm/tinyusb.rev` (network).

| Variable | Default | Meaning |
|---|---|---|
| `Q9_OS` | `$(Q9SDK)/SRC/Q9-OS` | Q9-OS checkout |
| `Q9_TOOLS` | `$(Q9SDK)/SRC/Q9-Tools` | Q9-Tools checkout (commands, `fat` for the SD image) |
| `Q9_DIST` | `$(Q9SDK)/../Q9-Dist` | output root, never inside the SDK |
| `VERSION` | `dev` | version in the ZIP name and in `BUILD.txt` |
| `SD_SIZE` | `4G` | size of `sd.img`; Q9 needs SDHC (QEMU: larger than 2G, a power of two) |

## Output

```
$(Q9_DIST)/ARM32/PIZERO/
├── BOOT/          q9zero.img, q9boot, config.txt
├── MEDIA/MIN/     startup, CMDS, SCRIPTS, SYS
├── MEDIA/sd.img   SD card image (FAT32, sparse) with BOOT + MIN, for the emulator
├── RUN/run.sh     starts the Pi Zero model of Q9-Flux
├── README*.md, INSTALL*.md (from DOC/), SHA256SUMS, BUILD.txt
$(Q9_DIST)/ZIP/q9-arm32-pizero-min-<version>.zip   BOOT + MIN as the SD card root, run.sh
```

The real SD card needs the Raspberry Pi firmware besides these files
(`DOC/INSTALL.md`). `config.txt` comes from `SD/` of this folder (not `BOOT/`: on a case-insensitive file
system qmake would take that folder for the target `boot`).

## Emulator

`flux-pizero` of Q9-Flux (add-on package `flux`) runs the distribution in QEMU
`raspi0`: `q9zero.img` loaded raw at `0x8000` as the firmware does, the SD card,
a USB hub with keyboard and mouse. The shell is on the terminal (serial console),
WinMan in a window. `qmake start` or `RUN/run.sh` starts it; in the unpacked ZIP
file `run.sh` builds a temporary SD image with `fat`. `qmake test` boots headless
and checks `mdir`, `dir /dd` and `devs` (`tests/boot_dist.py`); it is skipped when
`flux-pizero` is not installed. The full suite of the port is
`kernel/ports/arm32/test.py` in Q9-OS.
