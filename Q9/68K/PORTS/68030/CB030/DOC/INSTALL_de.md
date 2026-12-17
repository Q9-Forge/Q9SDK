# Q9 68K CB030 in Q9-Flux-68k installieren und starten

English version: [INSTALL.md](INSTALL.md)

1. Die ZIP-Datei in einen leeren Ordner entpacken und prüfen:
   `shasum -a 256 -c SHA256SUMS`.
2. `q9.exe` aus dem Zusatzpaket `flux` nach `EMU/` legen (oder in
   `$Q9SDK/DEVTOOLS/<host>/BIN` einrichten).
3. In einem Terminal starten: `sh run.sh`. Option: `--readonly` (der Emulator arbeitet auf einer
   Kopie von `disk.img`; Änderungen gehen verloren).

Ohne `--readonly` schreibt Q9 in `disk.img`; die ZIP-Datei aufheben, um neu anzufangen.

## Erster Start

Der Startcode meldet sich (`Q9-Boot CB030 (QCC)`), kopiert die Module ins RAM und startet den
Kernel; danach erscheint auf der Konsole im Terminal der Shell-Prompt `$`. Zum Ausprobieren:
`mdir`, `mfree`, `dir /dd/CMDS` und `echo hello`. Strg-] beendet den Emulator.

## Das echte Board

`q9rom.bin` ist das Abbild für den 512-KB-Flash des Boards. Auf dem echten Board ist es noch
nicht ausprobiert: die Konsole läuft mit 19200 Baud (DUART Kanal A), die RAM-Größe ist fest auf
16 MB, und die CompactFlash-Karte nimmt `disk.img` auf.
