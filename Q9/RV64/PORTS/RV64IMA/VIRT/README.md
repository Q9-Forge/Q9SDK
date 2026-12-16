# BSP VIRT (RV64, RV64IMA, emulator port)

German version: [README_de.md](README_de.md)

Board support package of the QEMU machine `virt` with a 64-bit RISC-V CPU (see
`DOC/05_ports.md`). It holds no source code: `q9makefile` describes the machine
(`PORT_*`) and builds the distribution from `SRC/Q9-OS` (`kernel/ports/riscv64`)
and `SRC/Q9-Tools`. `RUN/run.sh` is the start script of the distribution: it
serves `/dd` with a DriveWire server (add-on `drivewire`) and runs a stock
`qemu-system-riscv64`.

```sh
cd $Q9SDK/Q9/RV64/PORTS/RV64IMA/VIRT
qmake                      # list of targets
qmake all                  # distribution and ZIP file
qmake test                 # boot a copy in QEMU and check it
qmake start                # start it on this terminal
```

Build tools: `riscv64-elf-gcc` and binutils (Homebrew), `ld.lld`; the build adds
the freestanding headers of Q9-Tools as a copy behind every include directory.
The DriveWire server comes from the add-on package `drivewire`
(`qmake drivewire` and `qmake install` in `$Q9SDK/DEVTOOLS`); `Q9_DRIVEWIRE`
points `run.sh` to a DriveWire checkout with a release build instead.
