# BSP ESP32 (XTENSA, LX6)

German version: [README_de.md](README_de.md)

Board support package of the original ESP32 with Xtensa LX6 cores and 4 MiB flash
(see `DOC/05_ports.md`); the QEMU of Espressif models it (machine `esp32`). It
holds no source code: `q9makefile` describes the machine (`PORT_*`) and builds the
distribution from `SRC/Q9-OS` (`kernel/ports/esp32`, volume with
`tools/image/esp32/write_volume.py`) and `SRC/Q9-Tools`.

```sh
cd $Q9SDK/Q9/XTENSA/PORTS/LX6/ESP32
qmake                      # list of targets
qmake all                  # distribution and ZIP file
qmake test                 # boot a copy in QEMU and check it
qmake start                # start it on this terminal
```

Needs `xtensa-esp32-elf-gcc` of the Espressif tool chain (`Q9E_CC`) and Python 3;
the build keeps `esptool` in a virtual environment below `kernel/ports/esp32/build`.
Runs in the QEMU of Espressif (`Q9E_QEMU`).
