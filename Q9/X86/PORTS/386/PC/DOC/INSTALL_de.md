# Q9 X86 PC in QEMU installieren und starten

English version: [INSTALL.md](INSTALL.md)

1. Die ZIP-Datei in einen leeren Ordner entpacken und prüfen:
   `shasum -a 256 -c SHA256SUMS`.
2. `qemu-system-i386` installieren.
3. Starten: `sh run.sh`. Optionen: `--memory 128M` (Voreinstellung 64M),
   `--readonly` (Änderungen an `disk.img` werden beim Beenden verworfen).

Ohne `--readonly` schreibt Q9 in `disk.img`; wer neu anfangen will, behält
eine Kopie der ZIP-Datei.

## Erster Start

Die Startprozedur zeigt die Begrüßung, das Datum und die Shell `q9$` an der
seriellen Konsole im Terminal. Zum Ausprobieren: `mdir`, `mfree`,
`dir /dd/CMDS` und `echo hallo`. Strg-A und danach X beendet QEMU.

## Echte PCs

Für einen echten PC braucht das BIOS ein Startmedium (z. B. einen USB-Stick).
Das baut heute `tools/image/x86` in Q9-OS; es soll Teil dieses BSP werden.
