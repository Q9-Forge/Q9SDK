# BSP VIRT (ARM64, Cortex-A72, emulator port)

German version: [README_de.md](README_de.md)

Board support package of the QEMU machine `virt` (see `DOC/05_ports.md`). It
holds no source code: `q9makefile` describes the machine (`PORT_*`) and builds
the distribution from `SRC/Q9-OS` (`kernel/ports/arm64` with `Q9A_DHF=1`) and
`SRC/Q9-Tools`. `RUN/run.sh` is the start script of the distribution.

`/dd` is a host directory reached through the Q9 device `q9-dhf`, which only
the QEMU of the add-on package `flux` has (`Q9-Flux/Q9-Flux-PI400`).

## Build and start

```sh
cd $Q9SDK/Q9/ARM64/PORTS/CORTEX-A72/VIRT
qmake                      # list of targets
qmake all                  # distribution and ZIP file
qmake test                 # boot a copy in the emulator and check it
qmake start                # start it on this terminal (qmake 0.31 or later)
Q9_FLUX=/path/to/Q9-Flux $Q9SDK/../Q9-Dist/ARM64/VIRT/RUN/run.sh
```

Variables `Q9_OS`, `Q9_TOOLS`, `Q9_DIST`, `VERSION` as in the BSP `PI400`.

## Output

```
$(Q9_DIST)/ARM64/VIRT/
├── BOOT/          q9boot.elf
├── MEDIA/MIN/     init.mod, CMDS, SCRIPTS
├── RUN/           run.sh
├── README*.md, INSTALL*.md (from DOC/), SHA256SUMS, BUILD.txt
$(Q9_DIST)/ZIP/q9-arm64-virt-min-<version>.zip   /dd root with q9boot.elf and run.sh
```
