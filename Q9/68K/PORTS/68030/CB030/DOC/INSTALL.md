# Installing and starting Q9 68K CB030 in Q9-Flux-68k

German version: [INSTALL_de.md](INSTALL_de.md)

1. Unpack the ZIP file into an empty folder and check it:
   `shasum -a 256 -c SHA256SUMS`.
2. Put `q9.exe` from the add-on package `flux` into `EMU/` (or install it in
   `$Q9SDK/DEVTOOLS/<host>/BIN`).
3. Start in a terminal: `sh run.sh`. Option: `--readonly` (the emulator works on a copy of
   `disk.img`; changes are discarded).

Without `--readonly` Q9 writes into `disk.img`; keep a copy of the ZIP file to start over.

## First start

The start code reports itself (`Q9-Boot CB030 (QCC)`), copies the modules into RAM and starts
the kernel; then the shell prompt `$` appears on the console in the terminal. Try `mdir`,
`mfree`, `dir /dd/CMDS` and `echo hello`. Ctrl-] ends the emulator.

## The real board

`q9rom.bin` is the image for the 512 KB flash of the board. It has not been tried on the real
board yet: the console runs at 19200 baud (DUART port A), the RAM size is fixed at 16 MB, and the
CompactFlash card takes `disk.img`.
