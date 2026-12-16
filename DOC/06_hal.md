# 6 Hardware abstraction: device classes, HAL and universal drivers

German version (detailed): [06_hal_de.md](06_hal_de.md)

Status: concept, agreed on 2026-12-16 in these points: HAL in the firmware; ten
classes, all optional except `console` 0, several devices per class; five functions
per device; fixed table with offsets; boot flow; base address handed over in two
registers and kept in a kernel global; a driver per class, a descriptor per device.
Open: virtio or Q9-VDEV, status codes, who makes the descriptors, boot information
layout. Nothing of it is built yet.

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

## Device classes

Every class is optional except `console` 0, which always exists so that output
can always be seen. **Each class can hold several devices**, numbered from 0
(two serial ports are `console` 0 and 1), each with its own table entry, state
and descriptor.

| No. | Class | Devices | Q9-OS driver |
|---|---|---|---|
| 1 | `console` | serial port or console on the framebuffer | `q9con` (SCF) |
| 2 | `block` | block devices for RBF and similar file managers (CF, IDE, SD, flash) | `q9blk` (RBF) |
| 3 | `file` | file devices that manage files themselves (DHF, DriveWire DWIO …) | `q9file` |
| 4 | `clock` | real-time clock and timer | kernel |
| 5 | `nvram` | non-volatile settings | `q9nv` |
| 6 | `net` | Ethernet, WLAN | `q9net` |
| 7 | `sound` | sound output (PCM buffers), synthesisers, MIDI | `q9snd` |
| 8 | `input` | keyboard, mouse, gamepad as events | `q9inp` |
| 9 | `video` | graphics: mode, framebuffer, palette, refresh | `q9vid`, WinMan |
| 10 | `system` | boot Q9, reboot, power off, watchdog, LEDs, temperature, CPU and memory info | kernel |

Optional also means a class need not be built at once. USB is no class but the
transport behind `input`, `block` or `net`. The framebuffer console stays
`console` and uses `video` and `input` inside. Later: `bus` (GPIO, I²C, SPI),
`random`.

## Call interface

- **Five functions per device**, the same in every class: `info`, `read`, `write`,
  `getstat`, `setstat` (status codes per class, after the Q9 `QSS_*` calls).
  Form: `int fn(void *state, uint32_t code, void *buffer, uint32_t *count)`;
  result `Q9_ERR_*`.
- **Fixed QBOOT table**: the system needs only its base address (boot information).
  All references are 32-bit offsets from the base, so the layout is the same on
  32- and 64-bit CPUs and the block (table, code, states) can be moved. Header:
  id `Q9HL`, version, device count, block size, board name, device list. Device
  entry (32 bytes): class, number, capabilities, name (8), interrupt vector and
  level, offsets of function table and state. Native byte order.
- **Rules:** short and non-blocking; interrupts belong to the kernel (it asks with
  `getstat`, acknowledges with `setstat`); no global data; re-entrant per device;
  versioned; position-independent code.
- **Placement:** on boards with slow ROM Q9-Boot copies the block to RAM.
- **Costs** of the firmware way: one extra call per access, no DMA or queues in the
  first version, firmware and system must match, a HAL fault hits the whole system.

## Booting Q9

Q9-Boot sets up CPU, memory and vectors, opens `console` 0 and builds the HAL table;
it then tries the boot sources in the order kept in `nvram`: ROM/flash, block device
(file `q9boot`), file device (DHF, DriveWire), network (TFTP, later), console
(serial download). It loads the boot stream `q9boot` (kernel and system modules),
checks the module headers and jumps to the kernel with the boot information
(memory list, HAL table base, boot device, options; fixed layout with offsets).
If no source works, Q9-Boot stays on `console` 0 with its command line. Through
`system` the running system can reboot, power off or choose the next boot source.

## Handing over to the kernel

The base address is passed, not fixed: in Q9-Boot the table is a label
(`q9hl_table`) placed by the linker; Q9-Boot writes its address (or that of the RAM
copy) into the boot information and jumps to the kernel with the id `Q9BI` and the
address of the boot information in two registers, following the C calling
convention: 68K `d0`/`a0`, X86 `eax`/`ebx` (as Multiboot), ARM32 `r0`/`r1`, ARM64
`x0`/`x1`, RV32/RV64 `a0`/`a1`, XTENSA `a2`/`a3`. The kernel entry is a C function
with two parameters, as `Q9X_KernelMain(signature, info_address)` today; the kernel
keeps the base address in a global variable of its system globals, where drivers
read it. A fixed
address, searching memory or a trap entry are not used.

## Drivers and descriptors

A driver per class and a descriptor per device of the table (`term` = console 0,
`dd` = block 0, `h0` = file device 0 …), so the system starts on a new board
without writing a driver. Descriptors name class and number only.

## Virtual interface of the emulators (open)

| | A: virtio-mmio | B: own Q9 devices (Q9-VDEV) |
|---|---|---|
| in QEMU | yes, on every `virt` machine (m68k, ARM64, RV64) | no, each device in our own QEMU |
| in Q9-Flux | to be added | simple, like DHF |
| HAL backend | larger (virtqueues), one shared core | very small |
| timer, clock | not in virtio (Goldfish or architecture timers) | own classes |
| maintenance | external, stable specification | our own |

Mixed forms are possible (virtio for console and block, Q9-VDEV for `file` (DHF) and the framebuffer console).

## Ports

BSPs (chapter 5) gain `PORT_HAL` (backends with addresses, e.g.
`console=mc68681:0xFFFFF000 block=cf_ide:0xFFFFE000 clock=mc68681`); `boot` builds Q9-Boot with them.

## Existing parts

Q9-Boot `qboot_hal.h` (console, storage, net ops), UART and framebuffer console,
`cb030_startup.S` (its CB030 memory map is an assumption; check it on the board);
Q9-OS chip drivers (knowledge for backends) and virtual drivers `tkvirt`, `rtvirt`,
`dhf`, `dwio`; Q9-Flux devices.

## Open

Variant A, B or mixed; status codes and capability bits per class; descriptors
generated by the BSP or by the kernel from the table; how the base address is
passed; first test on a `virt` machine (console, block, clock), then CB030
backends for DUART and CompactFlash; check the CB030 memory map on the board;
USB: a small stack in Q9-Boot (HID keyboard, mass storage for booting), the full
stack in Q9-OS (`driver/usb/README.md`) feeding `input`, `block`, `console`/`net`,
`sound` — how it takes over the devices from the HAL is open.
