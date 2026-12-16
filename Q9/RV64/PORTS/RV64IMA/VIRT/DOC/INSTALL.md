# Installing and starting Q9 RV64 in QEMU

German version: [INSTALL_de.md](INSTALL_de.md)

1. Unpack the ZIP file into an empty folder and check it:
   `shasum -a 256 -c SHA256SUMS`.
2. Install `qemu-system-riscv64`. Unpack the add-on package
   `q9-drivewire-<host>-<version>.zip` into the folder `EMU` inside it; without the
   package, set `Q9_DRIVEWIRE` to a DriveWire checkout with a release build.
3. Start: `sh run.sh` (option `--memory 256M`, default 128M). `run.sh` starts the
   DriveWire server on port 65508 (`Q9_DRIVEWIRE_PORT` changes it) and stops it
   when QEMU ends.

Q9 writes into the folder; keep a copy of the ZIP file to start over.

## First start

The shell `q9$` appears in the terminal. Try `mdir`, `mfree`, `dir /dd/CMDS` and
`echo hello`. Ctrl-A then X ends QEMU.
