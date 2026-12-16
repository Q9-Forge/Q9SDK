# Zusatzpaket flux

English version: [ADDON_FLUX.md](ADDON_FLUX.md)

Die Emulatoren, die das Q9-Projekt selbst baut, für einen Entwicklungsrechner
(Host):

| Datei | Zweck |
|---|---|
| `qemu-system-aarch64` | QEMU mit den Q9-Gerätemodellen (z. B. `q9-dhf`: `/dd` als Ordner auf dem Host) |
| `flux-q9-arm64` | Starter für den Port `ARM64/VIRT`; nimmt das QEMU daneben |
| `flux-pi400` | Starter für die Maschine Raspberry Pi 4B von QEMU |
| `q9.exe` | Q9-Flux-68k, Emulator des 68030-Boards CB030 |
| `REQUIRES.txt` | Homebrew-Pakete, die die Programme brauchen |
| `BUILD.txt`, `SHA256SUMS` | Version, Quellen, Prüfsummen |

## Installieren

1. Die Homebrew-Pakete aus `REQUIRES.txt` installieren.
2. Entweder die ZIP-Datei in den Ordner `EMU` einer Distribution entpacken oder
   sie für das ganze SDK mit `qmake install` in `$Q9SDK/DEVTOOLS` einrichten
   (kopiert die Programme nach `$Q9SDK/DEVTOOLS/<host>/BIN`). Die Startskripte
   `run.sh` der Distributionen suchen an beiden Stellen.

Die Programme sind für einen Host gebaut (z. B. macOS auf Apple-Prozessoren)
und laden die Homebrew-Bibliotheken nach; ein eigenständiges Paket ist geplant.

## Bauen

`qmake flux` in `$Q9SDK/DEVTOOLS`:

1. baut, falls es fehlt, das QEMU aus `SRC/Q9-Flux`: QEMU-Submodul holen,
   Q9-Overlay einspielen (`Q9-Flux-Devices/DHF/qemu/setup.py`), `configure`
   und `ninja` – beim ersten Mal einige Minuten;
2. prüft, dass das QEMU das Gerät `q9-dhf` kennt;
3. baut `q9.exe` (`make native` in `Q9-Flux-68k`);
4. stellt das Paket in `Q9-Dist/ADDONS/flux-<host>` zusammen, ermittelt die
   Homebrew-Pakete mit `otool -L` für `REQUIRES.txt` und schreibt die ZIP-Datei
   `q9-flux-<host>-<version>.zip`.

Mit `-DQ9_FLUX=/pfad/zu/Q9-Flux` lässt sich eine andere Arbeitskopie nehmen,
etwa eine, in der QEMU schon gebaut ist.
