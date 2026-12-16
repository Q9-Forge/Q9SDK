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
| `Q9_TOOLS` | `$(Q9SDK)/SRC/Q9-Tools` | Q9-Tools checkout |
| `Q9_DIST` | `$(Q9SDK)/../Q9-Dist` | output root, never inside the SDK |
| `VERSION` | `dev` | version in the ZIP name and in `BUILD.txt` |

Example with sibling working copies: `qmake -DQ9_OS=/path/to/Q9-OS -DVERSION=0.1 all`
(paths relative to this folder do not work; give absolute paths).

## Output

```
$(Q9_DIST)/ARM64/PI400/
├── BOOT/          q9pi400.img, q9boot, tryboot.txt, install-tryboot.sh
├── MEDIA/MIN/     startup, CMDS, SCRIPTS, SYS
├── README*.md, INSTALL*.md (from DOC/), SHA256SUMS, BUILD.txt
$(Q9_DIST)/ZIP/q9-arm64-pi400-min-<version>.zip   BOOT + MIN as the SD card root
```

The SD card is a FAT32 directory, so the port needs no `media` target. The texts
of the distribution are in `DOC/`.
