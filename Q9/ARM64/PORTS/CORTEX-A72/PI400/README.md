# BSP PI400 (ARM64, Cortex-A72)

German version: [README_de.md](README_de.md)

Board support package of the Raspberry Pi 400 (see `DOC/05_ports.md`). It holds
no source code: `q9makefile` describes the machine (`PORT_*`) and builds the
distribution from `SRC/Q9-OS` (kernel, loader, drivers, `kernel/ports/arm64`,
`Q9A_BOARD=pi400`) and `SRC/Q9-Tools` (commands).

## Build

```sh
. $Q9SDK/q9env.sh          # or export Q9SDK=/path/to/Q9SDK
cd $Q9SDK/Q9/ARM64/PORTS/CORTEX-A72/PI400
qmake                      # list of targets
qmake all                  # distribution and ZIP file
```

Needs Clang, `ld.lld` and the LLVM tools (`llvm-objcopy` …), `python3`, `zip`.

| Variable | Default | Meaning |
|---|---|---|
| `Q9_OS` | `$(Q9SDK)/SRC/Q9-OS` | Q9-OS checkout |
| `Q9_TOOLS` | `$(Q9SDK)/SRC/Q9-Tools` | Q9-Tools checkout (commands, `fat` for the SD image) |
| `Q9_FLUX` | `$(Q9SDK)/SRC/Q9-Flux` | Q9-Flux checkout (Pi 400 test) |
| `SD_SIZE` | `4G` | size of `sd.img`; Q9 needs SDHC (QEMU: larger than 2G, a power of two) |
| `Q9_DIST` | `$(Q9SDK)/../Q9-Dist` | output root, never inside the SDK |
| `VERSION` | `dev` | version in the ZIP name and in `BUILD.txt` |

Example with sibling working copies: `qmake -DQ9_OS=/path/to/Q9-OS -DVERSION=0.1 all`
(paths relative to this folder do not work; give absolute paths).

## Output

```
$(Q9_DIST)/ARM64/PI400/
├── BOOT/          q9pi400.img, q9boot, tryboot.txt, install-tryboot.sh
├── MEDIA/MIN/     startup, CMDS, SCRIPTS, SYS
├── MEDIA/sd.img   SD card image (FAT32, sparse) with BOOT + MIN, for the emulator
├── RUN/run.sh     starts the Pi 400 model of Q9-Flux
├── README*.md, INSTALL*.md (from DOC/), SHA256SUMS, BUILD.txt
$(Q9_DIST)/ZIP/q9-arm64-pi400-min-<version>.zip   BOOT + MIN as the SD card root, run.sh
```

The real SD card is a FAT32 directory; copy BOOT and MIN onto it. `media` builds the
same content as `sd.img` (Q9-Tools `fat`, no mtools needed) for the emulator. The
texts of the distribution are in `DOC/`.

## Emulator

The Pi 400 model of Q9-Flux (add-on package `flux`, QEMU `raspi4b` with `pi400=on`)
runs the distribution unchanged: the SD card in the EMMC2 slot, the screen in a window
and the built-in keyboard behind PCIe/VL805. `qmake start` or `RUN/run.sh` starts it;
in the unpacked ZIP file `run.sh` builds a temporary SD image with `fat`. Loader
messages appear on the terminal. `qmake test` boots headless and checks the shell
prompt and `dir` typed on the keyboard (`Q9-Flux-PI400/tests/flux_q9_pi400_test.py`);
it is skipped when the installed QEMU lacks the model.
