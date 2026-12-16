# Q9 auf dem ESP32 installieren und starten

English version: [INSTALL.md](INSTALL.md)

1. Die ZIP-Datei in einen leeren Ordner entpacken und prüfen:
   `shasum -a 256 -c SHA256SUMS`.
2. Das QEMU von Espressif installieren und `Q9E_QEMU` auf dessen
   `qemu-system-xtensa` setzen (oder es in den Unterordner `EMU` entpacken).
3. Starten: `sh run.sh` (Option `--readonly`: Änderungen am Flash werden beim
   Beenden verworfen).

Ohne `--readonly` schreibt Q9 in `q9esp32-flash.bin`; wer neu anfangen will,
behält eine Kopie der ZIP-Datei.

## Erster Start

Im Terminal (UART0) erscheinen die Meldung des Kernels und die Shell `q9$`. Zum
Ausprobieren: `mdir`, `mfree`, `dir /dd/CMDS` und `echo hallo`. Strg-A und
danach X beendet QEMU.

## Ein echtes Board

Das Flash-Abbild auf einen ESP32 mit 4 MiB Flash schreiben, z. B.
`esptool.py --chip esp32 write_flash 0x0 q9esp32-flash.bin`, und UART0 mit
115200 Baud öffnen. Dieser Weg ist mit dem BSP noch nicht erprobt.
