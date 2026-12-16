# Q9 ARM64 in QEMU installieren und starten

English version: [INSTALL.md](INSTALL.md)

1. Die ZIP-Datei in einen leeren Ordner entpacken und prüfen:
   `shasum -a 256 -c SHA256SUMS`.
2. Das Zusatzpaket `q9-flux-<host>-<version>.zip` in den Unterordner `EMU`
   entpacken. Ohne das Paket `Q9_FLUX` auf eine Arbeitskopie von Q9-Flux
   setzen, in der `Q9-Flux-PI400` gebaut ist.
3. Starten: `sh run.sh`. Optionen: `--memory 512M` (32M bis 3G, Voreinstellung
   128M), `--readonly` (Q9 kann den Ordner nicht ändern), `--drivewire PORT`.

Q9 schreibt in den Ordner; wer neu anfangen will, behält eine Kopie der
ZIP-Datei.

## Erster Start

Im Terminal erscheint die Shell `q9$`. Zum Ausprobieren: `mdir`, `mfree`,
`dir /dd/CMDS` und `echo hallo`. `halt` hält Q9 an, Strg-A und danach X
beendet QEMU.
