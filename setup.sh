#!/bin/bash

set -e

echo "Cloning gem5..."
git clone https://github.com/gem5/gem5.git
cd gem5

echo "Installing dependencies..."
sudo apt update
sudo apt install -y \
    python3 scons build-essential m4 \
    libprotobuf-dev protobuf-compiler libprotoc-dev \
    libgoogle-perftools-dev libboost-all-dev \
    python3-dev python3-six python3-pyelftools \
    libsqlite3-dev zlib1g-dev aarch64-linux-gnu-g++ riscv64-linux-gnu-g++ \
    gcc-riscv64-linux-gnu g++-riscv64-linux-gnu g++-arm-linux-gnueabihf

sudo apt install -y gdb

sudo ln -s /usr/bin/riscv64-linux-gnu-g++ /usr/local/bin/riscv64-unknown-linux-gnu-g++
sudo ln -s /usr/bin/riscv64-linux-gnu-gcc /usr/local/bin/riscv64-unknown-linux-gnu-gcc
sudo ln -s /usr/bin/riscv64-linux-gnu-ar /usr/local/bin/riscv64-unknown-linux-gnu-ar

echo "Building gem5 for ALL targets..."
scons build/ALL/gem5.opt -j$(nproc)
scons -C util/m5 build/x86/out/m5
scons -C util/m5 build/arm64/out/m5
scons -C util/m5 build/riscv/out/m5

echo "Build complete. Binary located at: build/ALL/gem5.opt"
