# Q9 für den Raspberry Pi Zero

Englische Fassung: [README.md](README.md)

Q9 ist ein kleines Echtzeit-Multitasking-System. Diese Distribution startet es
direkt auf einem originalen Raspberry Pi Zero oder Zero W (ARM1176) von einer
SD-Karte: Darunter läuft kein Linux. Der Port stammt von Boisy Pitre
(`Q9-OS/kernel/ports/arm32`).

## Inhalt

| Teil | Dateien |
|---|---|
| Boot | `q9zero.img` (lädt die Pi-Firmware nach `0x8000`), `q9boot` (Kernel und Startmodule), `config.txt` (Firmware-Einstellungen) |
| Schicht MIN | `startup`, `CMDS` (Befehle), `SCRIPTS` (Fensterprozeduren), `SYS` (Schriften, Mauszeiger) |
| Emulator | `run.sh` (Pi-Zero-Modell von Q9-Flux, Zusatzpaket `flux`) |
| Prüfung | `SHA256SUMS`, `BUILD.txt` (Version und Commits der Quellen) |

Die Schicht MIN enthält die üblichen Werkzeuge, aber keinen Compiler.

## Was man braucht

- Raspberry Pi Zero oder Zero W, HDMI-Bildschirm, Netzteil
- eine SD-Karte (SDHC)
- die Raspberry-Pi-Firmware: `bootcode.bin`, `start.elf`, `fixup.dat` aus einer
  Bootpartition von Raspberry Pi OS (beim Zero W zusätzlich `overlays/disable-bt.dtbo`)
- für die Konsole: einen USB-Seriell-Adapter an GPIO14/15 (115200 8N1) oder den
  USB-Datenanschluss (USB CDC); für WinMan: einen Micro-USB-OTG-Adapter mit Hub,
  USB-Tastatur und Maus

Installation: [INSTALL_de.md](INSTALL_de.md). Ohne Hardware startet `run.sh` die
Distribution im Emulator (Zusatzpaket `flux` von Q9-Flux in `EMU/` oder in
`$Q9SDK/DEVTOOLS/<host>/BIN`): die Shell im Terminal, WinMan in einem Fenster.
