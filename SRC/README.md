# SRC

German version: [README_de.md](README_de.md)

Sources of the Q9 system. Every directory below is a repository of its own,
included as a git submodule.

| Directory | Repository | Content |
|---|---|---|
| `Q9-OS/` | `Q9-Forge/Q9-OS` | kernel, I/O manager, file managers, drivers, interface headers |
| `Q9-QCC/` | `Q9-Forge/Q9-QCC` | C compiler and qmake |
| `Q9-Tools/` | `Q9-Forge/Q9-Tools` | Q9 programs for the target system |
| `Q9-Flux/` | `Q9-Forge/Q9-Flux` | emulator (built into `DEVTOOLS/`) |
| `Q9-Boot/` | `Q9-Forge/Q9-Boot` | boot code: own CB030 boot ROM (private repository) |

## Setting up

Once, when cloning (the local directory is called `Q9SDK`):

```sh
git clone git@github.com:Q9-Forge/Q9SDK.git Q9SDK
cd Q9SDK
git submodule update --init
git config submodule.recurse true
git config fetch.recurseSubmodules on-demand
```

After that `git pull` and `git checkout` in `Q9SDK` bring the submodules to
the recorded state; no `git submodule` command is needed.
`git submodule update --init` deliberately takes only the four repositories,
not their own third-party submodules (Q9-Flux: two QEMU trees, tvision); fetch
one of those only where it is needed, e.g.
`git -C SRC/Q9-Flux submodule update --init Q9-Flux-68k/third_party/tvision`.

## Working in a submodule

`SRC/Q9-OS` and the others are normal repositories: branch, commit, push and
open the pull request there as before. The submodule is checked out at a
commit, not on a branch, so start with `git switch main` (or a new branch).
A `git pull` in `Q9SDK` puts the submodules back on the recorded commit, so
commit and push work in a submodule before that.

## Updates

The workflow `.github/workflows/update-submodules.yml` moves every submodule
to the latest `main` of its repository every hour and commits the new state
to `Q9SDK`; it can also be started by hand in the Actions tab ("Run
workflow"). Nobody has to update the SDK after a merge. `Q9-Boot` is private,
so the workflow skips it; after a merge there, move it by hand in a PR
(`git update-index --cacheinfo 160000,<sha>,SRC/Q9-Boot`).
