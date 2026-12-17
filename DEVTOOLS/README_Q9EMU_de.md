# q9emu – ein Starter für alle Q9-Emulatoren

English version: [README_Q9EMU.md](README_Q9EMU.md)

`qmake install` in `$Q9SDK/DEVTOOLS` legt `q9emu` nach `$Q9SDK/DEVTOOLS/<host>/BIN`.

```sh
q9emu                          # Emulator-Architekturen und Konfigurationen
q9emu RV64/VIRT --memory 256M  # eine Konfiguration starten (rv64-virt geht auch)
q9emu --dist ORDNER ARM64/VIRT # die Distribution in ORDNER nehmen
```

Ohne Parameter fragt `q9emu` jedes Emulator-Programm, das es findet, was es anbietet:

- die Q9-Flux-Programme (`q9.exe`, `flux-q9-arm64`, `flux-pi400`) beantworten `--q9-info`
  (`q9-info 1`, danach je Konfiguration `config <ARCH>/<NAME> <Beschreibung>`); ein älterer
  Bau ohne die Abfrage erscheint mit `?`;
- ein gewöhnliches QEMU wird mit `-machine help` gefragt: `qemu-system-riscv64` (`virt` →
  `RV64/VIRT`), `qemu-system-i386` (`pc` → `X86/PC`), `qemu-system-xtensa` (`esp32` →
  `XTENSA/ESP32`, das kennt nur das QEMU von Espressif).

Gesucht wird in `./EMU`, neben `q9emu`, in `$Q9SDK/DEVTOOLS/<host>/BIN`, in `$Q9_FLUX` und
`$Q9E_QEMU` und im `PATH`; es gilt die erste Fundstelle. `run.sh` in der Liste heißt: Eine
Distribution der Konfiguration ist vorhanden.

`q9emu ARCH/NAME [Optionen]` startet das `run.sh` der Distribution: das entpackte ZIP im
aktuellen Ordner, den Ordner aus `--dist` oder `$Q9_DIST/ARCH/NAME` (Voreinstellung
`$Q9SDK/../Q9-Dist`). Ohne Distribution (z. B. `68K/CB030`, `ARM64/PI400`) bekommt das
Emulator-Programm selbst die Optionen. Q9 schreibt in den Ordner der Distribution.
