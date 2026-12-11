# Q9/SYS

System files common to all CPUs: errmsg, termcap, password, startup,
qmake.conf (-> `/dd/SYS`).

`qmake.conf` is the shared toolchain configuration of the SDK, one section per
host/compiler/target combination. With `Q9SDK` set, qmake loads
`$Q9SDK/Q9/SYS/qmake.conf` before any `TOOLCHAIN_FILE` of a project; `-C DIR`
still takes precedence. The file is a copy of
`SRC/Q9-QCC/Q9-Make/toolchains/qmake.conf`; this one is the file in use. Since
qmake 0.30 it is written in block form (`[letters: ...]`, `[host: ...]`,
`[target: ...]`), which the `[target: ...]` sections of the q9makefiles need;
it requires qmake 0.30 or later in `DEVTOOLS/*/BIN`.
