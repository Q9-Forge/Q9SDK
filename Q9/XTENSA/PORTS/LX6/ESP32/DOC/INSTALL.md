# Installing and starting Q9 on the ESP32

German version: [INSTALL_de.md](INSTALL_de.md)

1. Unpack the ZIP file into an empty folder and check it:
   `shasum -a 256 -c SHA256SUMS`.
2. Install the QEMU of Espressif and set `Q9E_QEMU` to its `qemu-system-xtensa`
   (or unpack it into the folder `EMU`).
3. Start: `sh run.sh` (option `--readonly`: changes to the flash are discarded when
   QEMU ends).

Without `--readonly` Q9 writes into `q9esp32-flash.bin`; keep a copy of the ZIP
file to start over.

## First start

The kernel sign-on and the shell `q9$` appear in the terminal (UART0). Try `mdir`,
`mfree`, `dir /dd/CMDS` and `echo hello`. Ctrl-A then X ends QEMU.

## A real board

Write the flash image to an ESP32 with 4 MiB flash, e.g.
`esptool.py --chip esp32 write_flash 0x0 q9esp32-flash.bin`, and open UART0 with
115200 baud. This way is not tested by the BSP yet.
