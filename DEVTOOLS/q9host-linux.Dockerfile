# Build container for the Linux development computers (DEVTOOLS/q9host.sh): the host tools
# (q9setup.sh devtools) and the add-on package flux (QEMU with the Q9 devices, Q9-Flux-68k).
# Debian 12 (glibc 2.36), so that the programs also run on older Linux systems and in WSL.
# Built for linux/amd64 (LINUX_X86_64) and linux/arm64 (LINUX_ARM64).
FROM debian:bookworm-slim
RUN apt-get update && DEBIAN_FRONTEND=noninteractive apt-get install -y --no-install-recommends \
        build-essential git python3 python3-venv python3-tomli ninja-build meson pkg-config flex bison \
        libglib2.0-dev libpixman-1-dev libsdl2-dev libslirp-dev libcapstone-dev \
        patchelf zip file ca-certificates \
    && rm -rf /var/lib/apt/lists/*
