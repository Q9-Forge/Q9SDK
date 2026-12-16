# Installing and starting Q9 X86 PC in QEMU

German version: [INSTALL_de.md](INSTALL_de.md)

1. Unpack the ZIP file into an empty folder and check it:
   `shasum -a 256 -c SHA256SUMS`.
2. Install `qemu-system-i386`.
3. Start: `sh run.sh`. Options: `--memory 128M` (default 64M), `--readonly`
   (changes to `disk.img` are discarded when QEMU ends).

Without `--readonly` Q9 writes into `disk.img`; keep a copy of the ZIP file to
start over.

## First start

The startup procedure shows the message of the day, the date and the shell `q9$`
on the serial console in the terminal. Try `mdir`, `mfree`, `dir /dd/CMDS` and
`echo hello`. Ctrl-A then X ends QEMU.

## Real PCs

Booting a real PC needs a boot medium for the BIOS (e.g. a USB stick); that is
built by `tools/image/x86` in Q9-OS and will become part of this BSP.
