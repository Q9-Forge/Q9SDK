# q9emu – one launcher for all Q9 emulators

German version: [README_Q9EMU_de.md](README_Q9EMU_de.md)

`qmake install` in `$Q9SDK/DEVTOOLS` puts `q9emu` into `$Q9SDK/DEVTOOLS/<host>/BIN`.

```sh
q9emu                          # emulator architectures and configurations
q9emu RV64/VIRT --memory 256M  # start a configuration (rv64-virt works too)
q9emu --dist DIR ARM64/VIRT    # take the distribution in DIR
```

Without arguments `q9emu` asks every emulator program it finds what it offers:

- the Q9-Flux programs (`q9.exe`, `flux-q9-arm64`, `flux-pi400`) answer `--q9-info`
  (`q9-info 1`, then `config <ARCH>/<NAME> <description>` per configuration); an older
  build without it is listed with `?`;
- a stock QEMU is asked with `-machine help`: `qemu-system-riscv64` (`virt` → `RV64/VIRT`),
  `qemu-system-i386` (`pc` → `X86/PC`), `qemu-system-xtensa` (`esp32` → `XTENSA/ESP32`, only
  the QEMU of Espressif knows it).

Programs are looked for in `./EMU`, beside `q9emu`, in `$Q9SDK/DEVTOOLS/<host>/BIN`, in
`$Q9_FLUX` and `$Q9E_QEMU`, and in `PATH`; the first one found counts. `run.sh` in the list
means that a distribution of the configuration was found.

`q9emu ARCH/NAME [options]` starts the `run.sh` of the distribution: the unpacked ZIP file in
the current folder, the folder given with `--dist`, or `$Q9_DIST/ARCH/NAME` (default
`$Q9SDK/../Q9-Dist`). Without a distribution (e.g. `68K/CB030`, `ARM64/PI400`) the emulator
program itself gets the options. Q9 writes into the distribution folder.
