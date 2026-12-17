# Add-on package drivewire

German version: [ADDON_DRIVEWIRE_de.md](ADDON_DRIVEWIRE_de.md)

The DriveWire server of Boisy Pitre (the Swift host of
[DrPitre/DriveWire](https://github.com/DrPitre/DriveWire); the SDK carries our fork
[Q9-Forge/DriveWire](https://github.com/Q9-Forge/DriveWire) as the submodule `SRC/DriveWire`), for one development system (host). Ports without a Q9 device model for
`/dd` (e.g. `RV64/VIRT`) reach the host folder through its RFM (remote file manager).

| File | Purpose |
|---|---|
| `drivewire-server` | DriveWire server; `run.sh` starts it with `--tcp-port` and `--rfm-root` |
| `REQUIRES.txt` | Homebrew packages the program needs (none so far) |
| `BUILD.txt`, `SHA256SUMS` | version, sources, checksums |

## Install

Either unpack the ZIP file into the folder `EMU` of a distribution, or install it for the
whole SDK with `qmake install` in `$Q9SDK/DEVTOOLS` (copies the program to
`$Q9SDK/DEVTOOLS/<host>/BIN`). The start scripts `run.sh` of the distributions look in both
places.

## Build

`qmake drivewire` in `$Q9SDK/DEVTOOLS`:

1. takes the submodule `SRC/DriveWire` as it is checked out (`git submodule update --init`
   if it is missing);
2. builds the server with `swift build -c release --product drivewire-server`;
3. checks that the server knows `--rfm-root`;
4. puts the package together in `Q9-Dist/ADDONS/drivewire-<host>` and writes the ZIP file
   `q9-drivewire-<host>-<version>.zip`.

`-DDRIVEWIRE=/path/to/DriveWire` builds another checkout.

DriveWire has no licence file yet (to be agreed with Boisy Pitre); until there is one, the
package is for our own use.
