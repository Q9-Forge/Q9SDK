# Q9 auf dem Raspberry Pi 400 installieren

English version: [INSTALL.md](INSTALL.md)

Zuerst die Dateien prüfen: `shasum -a 256 -c SHA256SUMS` im entpackten Ordner.

## A: Probestart aus Raspberry Pi OS (erprobter Weg)

Der Pi behält seine Karte mit Raspberry Pi OS. Q9 startet einmal; nach dem
nächsten Aus- und Einschalten kommt wieder Linux.

1. `q9boot`, `startup`, `CMDS`, `SCRIPTS` und `SYS` auf die Boot-Partition
   kopieren (`/boot/firmware`, bei älteren Systemen `/boot`).
2. `q9pi400.img`, `tryboot.txt` und `install-tryboot.sh` auf dem Pi in einen
   Ordner kopieren und dort `sudo sh install-tryboot.sh` aufrufen. Das Skript
   sichert die bisherigen Dateien, installiert den Lader und startet den Pi
   einmal mit Q9.

## B: SD-Karte nur für Q9 (noch nicht erprobt)

1. Die Karte mit MBR partitionieren; die erste Partition ist FAT32.
2. Die Firmware-Dateien einer Boot-Partition von Raspberry Pi OS darauf
   kopieren (`start4.elf`, `fixup4.dat`, `bcm2711-rpi-400.dtb`, den Ordner
   `overlays`).
3. Die ZIP-Datei in die Wurzel der Karte entpacken.
4. `tryboot.txt` in `config.txt` umbenennen.

## Erster Start

Q9 zeigt seine Shell auf HDMI; eine zweite Shell läuft an der seriellen
USB-Schnittstelle (`/t0`). Zum Ausprobieren: `help`, `mdir`, `mfree`,
`dir /dd/CMDS` und `wgrid`. `halt` hält das System an.

## Aktualisieren

Ein laufendes Q9 empfängt neue Dateien mit `ddsync` über die serielle
USB-Schnittstelle; siehe `kernel/ports/arm64/pi400/native/INSTALL.md` in
Q9-OS.

## Eigenen Port ableiten

Für einen anderen Rechner mit Cortex-A72 diesen BSP-Ordner des SDK
(`Q9/ARM64/PORTS/CORTEX-A72/PI400`) kopieren, im `q9makefile` die
Beschreibung `PORT_*` und die Verweise auf die Module anpassen und
rechnereigenen Code in `SRC/Q9-OS` ablegen. Regeln: `DOC/05_ports_de.md` im
SDK.
