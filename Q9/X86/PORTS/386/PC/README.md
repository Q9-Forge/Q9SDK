# BSP PC (X86, 386)

German version: [README_de.md](README_de.md)

Board support package of a PC with a legacy BIOS and an x86 CPU from the 80386
on (see `DOC/05_ports.md`); QEMU's machine `pc` models it. It holds no source
code: `q9makefile` describes the machine (`PORT_*`) and builds the distribution
from `SRC/Q9-OS` (`tools/image/x86/mk_x86_image.sh`) and `SRC/Q9-Tools`. It is
the first BSP with the target `media`: the RBF disk `disk.img` is written from
`q9boot` and the MIN layer with `rbf` of Q9-Tools (`RBF`, `DISK_SIZE`).

```sh
cd $Q9SDK/Q9/X86/PORTS/386/PC
qmake                      # list of targets
qmake all                  # distribution and ZIP file
qmake test                 # boot a copy in QEMU and check it
qmake start                # start it on this terminal
```

Needs Clang and `ld.lld` for the build, `qemu-system-i386` to run it. Boot media
for real PCs are not part of the BSP yet.
