# Q9 RV64 in QEMU installieren und starten

English version: [INSTALL.md](INSTALL.md)

1. Die ZIP-Datei in einen leeren Ordner entpacken und prüfen:
   `shasum -a 256 -c SHA256SUMS`.
2. `qemu-system-riscv64` installieren. Das Zusatzpaket
   `q9-drivewire-<host>-<version>.zip` in den Unterordner `EMU` entpacken; ohne
   das Paket `Q9_DRIVEWIRE` auf eine Arbeitskopie von DriveWire mit
   Release-Build setzen.
3. Starten: `sh run.sh` (Option `--memory 256M`, Voreinstellung 128M). `run.sh`
   startet den DriveWire-Server auf Port 65508 (`Q9_DRIVEWIRE_PORT` ändert ihn)
   und beendet ihn, wenn QEMU endet.

Q9 schreibt in den Ordner; wer neu anfangen will, behält eine Kopie der
ZIP-Datei.

## Erster Start

Im Terminal erscheint die Shell `q9$`. Zum Ausprobieren: `mdir`, `mfree`,
`dir /dd/CMDS` und `echo hallo`. Strg-A und danach X beendet QEMU.
