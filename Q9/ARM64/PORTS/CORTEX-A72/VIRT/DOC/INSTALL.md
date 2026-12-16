# Installing and starting Q9 ARM64 in QEMU

German version: [INSTALL_de.md](INSTALL_de.md)

1. Unpack the ZIP file into an empty folder and check it:
   `shasum -a 256 -c SHA256SUMS`.
2. Unpack the add-on package `q9-flux-<host>-<version>.zip` into the folder
   `EMU` inside it. Without the package, set `Q9_FLUX` to a Q9-Flux checkout
   whose `Q9-Flux-PI400` is built.
3. Start: `sh run.sh`. Options: `--memory 512M` (32M to 3G, default 128M),
   `--readonly` (Q9 cannot change the folder), `--drivewire PORT`.

Q9 writes into the folder; keep a copy of the ZIP file to start over.

## First start

The shell `q9$` appears in the terminal. Try `mdir`, `mfree`, `dir /dd/CMDS`
and `echo hello`. `halt` stops Q9, Ctrl-A then X ends QEMU.
