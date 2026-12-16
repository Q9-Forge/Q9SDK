# Q9 für den ESP32 (XTENSA ESP32)

English version: [README.md](README.md)

Q9 ist ein kleines Echtzeit-Multitasking-System. Diese Distribution startet Q9
auf dem klassischen ESP32 (Xtensa LX6, 4 MiB Flash), im QEMU von Espressif oder
auf einem Board. `/dd` ist ein RBF-Volume im Flash.

| Teil | Dateien |
|---|---|
| Boot | `q9esp32-base.bin` (Flash-Abbild ohne Volume), `Q9Boot` (Kernel und Boot-Module) |
| Flash | `q9esp32-flash.bin` (4 MiB: Lader, Kernel, RBF-Volume mit `Q9Boot` und der Schicht MIN) |
| Start | `run.sh` |
| Schicht MIN | `CMDS` (Befehle), `SYS/startup` |
| Prüfung | `SHA256SUMS`, `BUILD.txt` (Version und Commits der Quellen) |

Auf dem ESP32 gibt es keinen Compiler und damit keine Schicht `DEV`.

## Was man braucht

Das QEMU von Espressif (`qemu-system-xtensa` mit der Maschine `esp32`, aus den
Releases von github.com/espressif/qemu); einem gewöhnlichen QEMU fehlt diese
Maschine.

Installation und Start: [INSTALL_de.md](INSTALL_de.md). Quellcode: das Repo
`Q9SDK` mit `git clone --recurse-submodules` klonen.
