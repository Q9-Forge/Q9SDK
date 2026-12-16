# Q9/ARM64

CPU family ARM64: ports and, later, programs, headers and libraries.
`qmake` here lists the ports and targets; `qmake all` builds the distribution of each and
the DEV layer (`qmake dev`: native compiler, libraries and headers into
`$Q9_DIST/ARM64/DEV` and `q9-arm64-dev-<version>.zip`, which unpacks into `/dd` on top of
the MIN layer of PI400 or VIRT). `qmake test` also compiles and runs a program on VIRT
with the DEV layer.
