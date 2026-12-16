# Installing Q9 on the Raspberry Pi 400

German version: [INSTALL_de.md](INSTALL_de.md)

Check the files first: `shasum -a 256 -c SHA256SUMS` in the unpacked folder.

## A: Trial boot from Raspberry Pi OS (tested way)

The Pi keeps its Raspberry Pi OS card. Q9 starts once; the next power cycle
returns to Linux.

1. Copy `q9boot`, `startup`, `CMDS`, `SCRIPTS` and `SYS` to the boot partition
   (`/boot/firmware`, or `/boot` on older systems).
2. Copy `q9pi400.img`, `tryboot.txt` and `install-tryboot.sh` into one folder on
   the Pi and run `sudo sh install-tryboot.sh` there. It saves the previous
   files, installs the loader and restarts the Pi once into Q9.

## B: SD card only for Q9 (not tested yet)

1. Partition the card with MBR; the first partition is FAT32.
2. Copy the firmware files of a Raspberry Pi OS boot partition onto it
   (`start4.elf`, `fixup4.dat`, `bcm2711-rpi-400.dtb`, the folder `overlays`).
3. Unpack the ZIP file into the root of the card.
4. Rename `tryboot.txt` to `config.txt`.

## First start

Q9 shows its shell on HDMI; a second shell runs on the USB serial port (`/t0`).
Try `help`, `mdir`, `mfree`, `dir /dd/CMDS` and `wgrid`. `halt` stops the
system.

## Updates

Running Q9 receives new files over the USB serial port with `ddsync`; see
`kernel/ports/arm64/pi400/native/INSTALL.md` in Q9-OS.

## Deriving a port of one's own

For another machine with a Cortex-A72 copy this BSP folder of the SDK
(`Q9/ARM64/PORTS/CORTEX-A72/PI400`), change the `PORT_*` description and the
module references in its `q9makefile`, and put machine-specific code into
`SRC/Q9-OS`. Rules: `DOC/05_ports.md` of the SDK.
