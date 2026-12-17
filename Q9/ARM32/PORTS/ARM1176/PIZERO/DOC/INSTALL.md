# Installing Q9 on the Raspberry Pi Zero

German version: [INSTALL_de.md](INSTALL_de.md)

Check the files first: `shasum -a 256 -c SHA256SUMS` in the unpacked folder.

## SD card

1. Partition the card with MBR; the first partition is FAT32.
2. Copy the firmware files of a Raspberry Pi OS boot partition onto it:
   `bootcode.bin`, `start.elf`, `fixup.dat`; on a Zero W also
   `overlays/disable-bt.dtbo`.
3. Unpack the ZIP file into the root of the card. Its `config.txt` loads
   `q9zero.img` at `0x8000` in 32-bit mode and enables the serial port.

To share a card with the Pi 400, build the Zero files into a subfolder instead
(`Q9_DD_SUBDIR=ZERO`, see `kernel/ports/arm32/README.md` in Q9-OS).

## First start

Connect HDMI before power-up. The shell runs on the serial port (GPIO14/15,
115200 8N1) and on the USB data port (USB CDC). With a micro-USB OTG adapter,
a hub, a USB keyboard and a mouse attached before power-up, WinMan runs on HDMI.
Try `mdir`, `mfree`, `devs`, `dir /dd/SCRIPTS` and `windows`. If the card is
missing or damaged, the recovery monitor answers at `zero>`.

## Emulator

`RUN/run.sh` (in the unpacked ZIP file: `run.sh`) starts the distribution in
the Pi Zero model of Q9-Flux. It needs the add-on package `flux` in `EMU/` or
installed in `$Q9SDK/DEVTOOLS/<host>/BIN`.
