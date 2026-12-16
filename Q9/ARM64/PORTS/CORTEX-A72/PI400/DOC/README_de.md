# Q9 für den Raspberry Pi 400

English version: [README.md](README.md)

Q9 ist ein kleines Echtzeit-Multitasking-System. Diese Distribution startet es
direkt auf einem Raspberry Pi 400 von der SD-Karte; darunter läuft kein Linux.

## Inhalt

| Teil | Dateien |
|---|---|
| Boot | `q9pi400.img` (lädt die Firmware des Pi), `q9boot` (Kernel und Systemmodule), `tryboot.txt` (Firmware-Einstellungen), `install-tryboot.sh` |
| Schicht MIN | `startup`, `CMDS` (Befehle), `SCRIPTS` (Prozeduren), `SYS` (Schriften, Mauszeiger) |
| Prüfung | `SHA256SUMS`, `BUILD.txt` (Version und Commits der Quellen) |

Die Schicht MIN enthält die üblichen Werkzeuge, aber keinen Compiler. Die
Schicht `DEV` (`q9-arm64-dev-<version>.zip`: Compiler, Bibliotheken, Header)
und die Schicht `SDK` (`q9-sdk-<version>.zip`: Quellen) werden darüber
entpackt.

## Was man braucht

- Raspberry Pi 400, HDMI-Bildschirm, Netzteil
- eine SD-Karte
- die Firmware des Raspberry Pi: eine SD-Karte mit Raspberry Pi OS oder die
  Dateien ihrer Boot-Partition

Installation: [INSTALL_de.md](INSTALL_de.md).

## Quellcode

Auf dem Entwicklungsrechner das SDK klonen:
`git clone --recurse-submodules` des Repos `Q9SDK`. Auf dem Pi die Schicht
`SDK` mit in diese Distribution aufnehmen; zusammen mit `DEV` lassen sich die
Quellen dann dort nativ übersetzen.
