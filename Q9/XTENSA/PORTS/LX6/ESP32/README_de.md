# BSP ESP32 (XTENSA, LX6)

English version: [README.md](README.md)

Board Support Package des klassischen ESP32 mit Xtensa-LX6-Kernen und 4 MiB
Flash (siehe `DOC/05_ports_de.md`); das QEMU von Espressif bildet ihn nach
(Maschine `esp32`). Es enthält keinen Quellcode: Das `q9makefile` beschreibt
den Rechner (`PORT_*`) und baut die Distribution aus `SRC/Q9-OS`
(`kernel/ports/esp32`, Volume mit `tools/image/esp32/write_volume.py`) und
`SRC/Q9-Tools`.

```sh
cd $Q9SDK/Q9/XTENSA/PORTS/LX6/ESP32
qmake                      # Übersicht der Ziele
qmake all                  # Distribution und ZIP-Datei
qmake test                 # Kopie in QEMU starten und prüfen
qmake start                # am Terminal starten
```

## Ziele

| Ziel | Ergebnis |
|---|---|
| `help` (ohne Ziel) | Übersicht |
| `boot` | baut Lader, Kernel und Module (`build.py`, `modules.py`, `pack.py`); `q9esp32-base.bin` und `Q9Boot` nach `BOOT/` |
| `min` | Schicht MIN nach `MEDIA/MIN/`: die Module ab Flash-Adresse `DISK_COMMANDS_FROM` als `CMDS`, leeres `SYS/startup` |
| `media` | `MEDIA/q9esp32-flash.bin`: das Basisabbild mit RBF-Volume aus `Q9Boot` und MIN |
| `dist` | dazu `RUN/run.sh`, README, INSTALL, `SHA256SUMS`, `BUILD.txt` |
| `zip` / `all` | ZIP-Datei; ihre Wurzel ist `/dd` mit dem Flash-Abbild und `run.sh` |
| `start` | startet die Distribution im QEMU von Espressif, direkt am Terminal |
| `test` | startet eine Kopie ohne Bediener und prüft Prompt, `dir`, `mdir`, `echo` |
| `clean` | löscht Arbeitsordner, Distribution und ZIP-Datei |

## Werkzeuge

Gebaut wird mit `xtensa-esp32-elf-gcc` aus der Werkzeugkette von Espressif
(Variable `Q9E_CC`) und Python 3; `esptool` legt der Bau in einer virtuellen
Umgebung unter `kernel/ports/esp32/build` an. Der Bau schreibt dort auch seine
Zwischenergebnisse (von git ignoriert). Gestartet wird im QEMU von Espressif
(`Q9E_QEMU`); `run.sh` prüft, dass das gefundene QEMU die Maschine `esp32`
kennt.
