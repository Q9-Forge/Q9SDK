# SRC

Englische Hauptfassung: [README.md](README.md)

Quellen des Q9-Systems. Jeder Ordner darunter ist ein eigenes Repo und als
git-Submodul eingebunden.

| Ordner | Repo | Inhalt |
|---|---|---|
| `Q9-OS/` | `Q9-Forge/Q9-OS` | Kernel, I/O-Manager, Dateimanager, Treiber, Schnittstellen-Header |
| `Q9-QCC/` | `Q9-Forge/Q9-QCC` | C-Compiler und qmake |
| `Q9-Tools/` | `Q9-Forge/Q9-Tools` | Q9-Programme für das Zielsystem |
| `Q9-Flux/` | `Q9-Forge/Q9-Flux` | Emulator (wird nach `DEVTOOLS/` gebaut) |
| `Q9-Boot/` | `Q9-Forge/Q9-Boot` | Bootcode: eigenes Boot-ROM des CB030 (privates Repo) |

## Einrichten

Einmal beim Klonen (der lokale Ordner heißt `Q9SDK`):

```sh
git clone git@github.com:Q9-Forge/Q9SDK.git Q9SDK
cd Q9SDK
git submodule update --init
git config submodule.recurse true
git config fetch.recurseSubmodules on-demand
```

Danach bringen `git pull` und `git checkout` in `Q9SDK` die Untermodule auf den
festgehaltenen Stand; ein `git submodule`-Befehl ist nicht nötig.
`git submodule update --init` holt bewusst nur die vier Repos, nicht deren
eigene Fremd-Untermodule (Q9-Flux: zweimal QEMU, tvision); eines davon nur bei
Bedarf holen, z. B.
`git -C SRC/Q9-Flux submodule update --init Q9-Flux-68k/third_party/tvision`.

## In einem Untermodul arbeiten

`SRC/Q9-OS` und die anderen sind normale Repos: Zweig anlegen, committen,
pushen und den Pull Request dort öffnen wie bisher. Das Untermodul steht auf
einem Commit, nicht auf einem Zweig; deshalb zuerst `git switch main` (oder
einen neuen Zweig anlegen).
Ein `git pull` in `Q9SDK` setzt die Untermodule wieder auf den festgehaltenen
Commit; Arbeit in einem Untermodul deshalb vorher committen und pushen.

## Aktualisierung

Der Workflow `.github/workflows/update-submodules.yml` zieht jedes Untermodul
stündlich auf das neueste `main` seines Repos nach und committet den neuen
Stand ins `Q9SDK`; im Reiter „Actions“ lässt er sich auch von Hand starten
(„Run workflow“). Nach einem Merge muss niemand das SDK nachziehen. `Q9-Boot`
ist privat, deshalb lässt der Workflow es aus; nach einem Merge dort wird es von
Hand in einem PR nachgezogen
(`git update-index --cacheinfo 160000,<sha>,SRC/Q9-Boot`).
