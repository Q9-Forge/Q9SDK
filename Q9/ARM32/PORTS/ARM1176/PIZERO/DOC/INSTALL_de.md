# Q9 auf dem Raspberry Pi Zero installieren

Englische Fassung: [INSTALL.md](INSTALL.md)

Zuerst die Dateien prüfen: `shasum -a 256 -c SHA256SUMS` im entpackten Ordner.

## SD-Karte

1. Die Karte mit MBR partitionieren; die erste Partition ist FAT32.
2. Die Firmware-Dateien einer Bootpartition von Raspberry Pi OS darauf kopieren:
   `bootcode.bin`, `start.elf`, `fixup.dat`; beim Zero W zusätzlich
   `overlays/disable-bt.dtbo`.
3. Die ZIP-Datei in die Wurzel der Karte entpacken. Ihre `config.txt` lädt
   `q9zero.img` im 32-Bit-Modus nach `0x8000` und schaltet die serielle
   Schnittstelle ein.

Für eine gemeinsame Karte mit dem Pi 400 kommen die Zero-Dateien in einen
Unterordner (`Q9_DD_SUBDIR=ZERO`, siehe `kernel/ports/arm32/README.md` in Q9-OS).

## Erster Start

HDMI vor dem Einschalten anschließen. Die Shell läuft auf der seriellen
Schnittstelle (GPIO14/15, 115200 8N1) und am USB-Datenanschluss (USB CDC). Mit
einem Micro-USB-OTG-Adapter, Hub, USB-Tastatur und Maus, vor dem Einschalten
angesteckt, läuft WinMan auf HDMI. Zum Ausprobieren: `mdir`, `mfree`, `devs`,
`dir /dd/SCRIPTS` und `windows`. Fehlt die Karte oder ist sie beschädigt,
meldet sich der Wiederherstellungsmonitor mit `zero>`.

## Emulator

`RUN/run.sh` (im entpackten ZIP: `run.sh`) startet die Distribution im
Pi-Zero-Modell von Q9-Flux. Dazu muss das Zusatzpaket `flux` in `EMU/` liegen
oder in `$Q9SDK/DEVTOOLS/<host>/BIN` installiert sein.
