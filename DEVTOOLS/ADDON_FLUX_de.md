# Zusatzpaket flux

English version: [ADDON_FLUX.md](ADDON_FLUX.md)

Die Emulatoren, die das Q9-Projekt selbst baut, für einen Entwicklungsrechner
(Host):

| Datei | Zweck |
|---|---|
| `qemu-system-aarch64` | QEMU mit den Q9-Gerätemodellen (z. B. `q9-dhf`: `/dd` als Ordner auf dem Host) und dem Pi-400-Modell (`-machine raspi4b,pi400=on`: SD-Karte an EMMC2, Tastatur über PCIe/VL805) |
| `flux-q9-arm64` | Starter für den Port `ARM64/VIRT`; nimmt das QEMU daneben |
| `flux-pi400` | Starter für die Maschine Raspberry Pi 4B von QEMU; `--q9 sd.img` startet Q9 auf dem Pi 400 (Port `ARM64/PI400`, Bildschirm im Fenster) |
| `qemu-system-arm` | QEMU für 32-Bit-Arm: `raspi0` (Raspberry Pi Zero) |
| `flux-pizero` | Starter für Q9 auf dem Pi Zero (Port `ARM32/PIZERO`, Shell im Terminal, WinMan im Fenster) |
| `fat` | Werkzeug für SD-Karten-Abbilder (FAT32, Python 3), von `run.sh` des Ports `ARM64/PI400` benutzt |
| `q9.exe` | Q9-Flux-68k, Emulator des 68030-Boards CB030 |
| `lib/` | die Bibliotheken, die die Programme laden (aus Homebrew übernommen) |
| `REQUIRES.txt` | Hinweis: keine Homebrew-Pakete nötig |
| `BUILD.txt`, `SHA256SUMS` | Version, Quellen, Prüfsummen |

## Installieren

Entweder die ZIP-Datei in den Ordner `EMU` einer Distribution entpacken oder sie
für das ganze SDK mit `qmake install` in `$Q9SDK/DEVTOOLS` einrichten (kopiert die
Programme und `lib/` nach `$Q9SDK/DEVTOOLS/<host>/BIN`). Die Startskripte `run.sh`
der Distributionen suchen an beiden Stellen.

Das Paket ist eigenständig: Die Programme sind für einen Host gebaut (z. B. macOS
auf Apple-Prozessoren) und laden ihre Bibliotheken aus `lib/` neben sich
(`@executable_path/lib`); Homebrew wird zum Ausführen nicht gebraucht. `lib/` muss
neben den Programmen bleiben.

## Bauen

`qmake flux` in `$Q9SDK/DEVTOOLS`:

1. baut das QEMU aus `SRC/Q9-Flux`, falls es fehlt oder ihm ein Overlay fehlt:
   QEMU-Submodul holen, Q9-Overlays einspielen (`Q9-Flux-Devices/DHF/qemu/setup.py`,
   `Q9-Flux-PI400/qemu/setup.py`), `configure` (nur beim ersten Mal) und `ninja` –
   beim ersten Mal einige Minuten;
   QEMU wird außerdem neu konfiguriert, wenn sich `QEMU_OPTIONS` geändert hat
   (festgehalten in `build/q9-qemu-options.txt`). Es wird schlank konfiguriert: nur, was
   flux nutzt (cocoa-Fenster, pixman, capstone, slirp), ohne SDL und seine Bildformate,
   TLS, VNC, curl, ssh, libusb, curses, GTK, OpenGL und Spice;
2. prüft, dass das QEMU das Gerät `q9-dhf` und das Pi-400-Modell kennt;
3. baut `q9.exe` (`make native` in `Q9-Flux-68k`);
4. stellt das Paket in `Q9-Dist/ADDONS/flux-<host>` zusammen;
5. macht es mit `q9bundle.py` eigenständig: alle Bibliotheken außerhalb des
   Systems (rekursiv) nach `lib/`, Ladebefehle auf `@executable_path/lib` und
   `@loader_path` umgeschrieben, neu signiert (ad hoc); linkt ein Programm SDL2
   (`sdl2-compat`), kommt SDL3, das es erst zur Laufzeit lädt, als
   `lib/libSDL3.dylib` dazu. Danach darf kein
   Programm mehr etwas aus `/opt/homebrew` laden (geprüft mit
   `DYLD_PRINT_LIBRARIES`);
6. schreibt die ZIP-Datei `q9-flux-<host>-<version>.zip`.

Zum Bauen braucht man weiter die Homebrew-Pakete, gegen die QEMU und `q9.exe`
gelinkt werden; nur das fertige Paket kommt ohne sie aus.

Mit `-DQ9_FLUX=/pfad/zu/Q9-Flux` lässt sich eine andere Arbeitskopie nehmen,
etwa eine, in der QEMU schon gebaut ist.
