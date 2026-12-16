# Zusatzpaket drivewire

English version: [ADDON_DRIVEWIRE.md](ADDON_DRIVEWIRE.md)

Der DriveWire-Server von Boisy Pitre ([DrPitre/DriveWire](https://github.com/DrPitre/DriveWire),
der Swift-Host), für einen Entwicklungsrechner (Host). Ports ohne Q9-Gerätemodell für `/dd`
(z. B. `RV64/VIRT`) erreichen den Ordner auf dem Host über dessen RFM (Remote File Manager).

| Datei | Zweck |
|---|---|
| `drivewire-server` | DriveWire-Server; `run.sh` startet ihn mit `--tcp-port` und `--rfm-root` |
| `REQUIRES.txt` | Homebrew-Pakete, die das Programm braucht (bisher keine) |
| `BUILD.txt`, `SHA256SUMS` | Version, Quellen, Prüfsummen |

## Installieren

Entweder die ZIP-Datei in den Ordner `EMU` einer Distribution entpacken oder sie für das
ganze SDK mit `qmake install` in `$Q9SDK/DEVTOOLS` einrichten (kopiert das Programm nach
`$Q9SDK/DEVTOOLS/<host>/BIN`). Die Startskripte `run.sh` der Distributionen suchen an
beiden Stellen.

## Bauen

`qmake drivewire` in `$Q9SDK/DEVTOOLS`:

1. klont DriveWire nach `Q9-Dist/.work/src/DriveWire`, falls es fehlt (ein eigener Klon,
   keine Arbeitskopie wird angefasst), und holt `origin/main`;
2. baut den Server mit `swift build -c release --product drivewire-server`;
3. prüft, dass der Server `--rfm-root` kennt;
4. stellt das Paket in `Q9-Dist/ADDONS/drivewire-<host>` zusammen und schreibt die
   ZIP-Datei `q9-drivewire-<host>-<version>.zip`.

`-DDRIVEWIRE=/pfad/zu/DriveWire -DDRIVEWIRE_REF=none` baut eine andere Arbeitskopie so,
wie sie ist; `-DDRIVEWIRE_REF=<commit>` legt eine Version fest.

DriveWire hat noch keine Lizenzdatei; bis dahin ist das Paket für den eigenen Gebrauch.
