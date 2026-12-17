# Q9/68K

CPU family 68K: programs, headers, libraries and ports.
`qmake` here lists the ports and targets; `qmake all` builds the distribution of each and
the DEV layer (`qmake dev`: native compiler, libraries and headers into `$Q9_DIST/68K/DEV`
and `q9-68k-dev-<version>.zip`, which unpacks into `/dd` on top of the MIN layer of CB030).
The compiler comes from the image build of CB030 (`qmake boot` there). `qmake test` also
compiles and runs a program natively on CB030 with the DEV layer (Q9-Flux-68k).
