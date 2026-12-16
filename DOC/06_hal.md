# 6 Hardware abstraction: device classes, HAL and universal drivers

German version (detailed): [06_hal_de.md](06_hal_de.md)

Status: concept for review; nothing of it is built yet.

## Goal

Q9 knows a fixed set of **device classes** with **one universal driver per class**
in Q9-OS. What differs between machines lives only in the **HAL** of the board's
firmware (Q9-Boot). A new board needs start-up code and the HAL parts for its chips,
no new Q9-OS driver. Start-up code, HAL and drivers are our own code; the current
CB030 ROM (Microware libraries) stays test code only.

## Terms

| Term | Meaning |
|---|---|
| device class | kind of device with fixed functions (console, block, timer …) |
| device | one instance of a class, e.g. console 0 = DUART channel A |
| HAL | part of the firmware (Q9-Boot) that offers the board's devices through a fixed call interface |
| backend | HAL part for one chip, e.g. `console/mc68681`, `block/cf_ide`, `console/virtio` |
| universal driver | Q9-OS driver of a class; calls only the HAL |
| virtual device | emulator device that exists only as a model |

## Layers

```
program → file manager (SCF, RBF …) → universal driver per class      (Q9-OS)
        ── HAL calls ──────────────────────────────────────────────────
        HAL in the firmware → backend → chip or virtual device        (port)
```

Q9-Boot uses the same HAL to load the kernel and run its own console.

## Device classes (first draft)

| Class | Functions | Q9-OS side |
|---|---|---|
| `console` | `put`, `get`, `status`, `config` | SCF driver `q9con` |
| `block` | `info`, `read`, `write`, `flush` | RBF driver `q9blk` |
| `timer` | `start`, `ack`, `count` | kernel tick |
| `rtc` | `get`, `set` | kernel clock |
| `video` | `info`, `mode`, `flush` | screen driver / WinMan |
| `input` | `read` (key, mouse event) | keyboard/mouse |
| `sound` | `info`, `play`, `stop` | sound manager |
| `net` | `info`, `send`, `recv` | later |
| `hostfs` | as DHF today | DHF manager (emulators) |
| `nvram` | `read`, `write` | Q9-Boot setup |

## Call interface

- **Discovery:** Q9-Boot builds a HAL table (id `Q9HL`, version, board, device list
  with class, number, name, capabilities, interrupt, function table, state) and
  passes its address in the boot information. Descriptors name class and number only.
- **Convention:** the C calling convention of the CPU family; first argument is the
  device state; result is a `Q9_ERR_*` code.
- **Rules:** functions are short and never block; interrupts belong to the kernel
  (the HAL names vector and level, the kernel calls `status`/`ack`); no memory of
  its own; re-entrant per device; versioned tables (new functions at the end).
- **Placement:** on boards with slow ROM Q9-Boot copies the HAL to RAM.
- **Costs** of the firmware way: one extra call per access (whole sectors, buffered
  console output), no DMA or queues in the first version, firmware and system must
  match (version check), a HAL fault hits the whole system (keep it small, host tests).

## Virtual interface of the emulators (open)

| | A: virtio-mmio | B: own Q9 devices (Q9-VDEV) |
|---|---|---|
| in QEMU | yes, on every `virt` machine (m68k, ARM64, RV64) | no, each device in our own QEMU |
| in Q9-Flux | to be added | simple, like DHF |
| HAL backend | larger (virtqueues), one shared core | very small |
| timer, clock | not in virtio (Goldfish or architecture timers) | own classes |
| maintenance | external, stable specification | our own |

Mixed forms are possible (virtio for console and block, Q9-VDEV for `hostfs`, Q9-Frame).

## Ports

BSPs (chapter 5) gain `PORT_HAL` (backends with addresses, e.g.
`console=mc68681:0xFFFFF000 block=cf_ide:0xFFFFE000`); `boot` builds Q9-Boot with them.

## Existing parts

Q9-Boot `qboot_hal.h` (console, storage, net ops), UART and framebuffer console,
`cb030_startup.S` (its CB030 memory map is an assumption; check it on the board);
Q9-OS chip drivers (knowledge for backends) and virtual drivers `tkvirt`, `rtvirt`,
`dhf`, `dwio`; Q9-Flux devices.

## Open

Variant A, B or mixed; classes and functions; exact HAL table and boot
information; first test on a `virt` machine with `q9con`/`q9blk`, then CB030
backends for DUART and CompactFlash.
