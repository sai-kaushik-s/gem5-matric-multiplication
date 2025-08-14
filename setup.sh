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
    libsqlite3-dev zlib1g-dev aarch64-linux-gnu-g++ riscv64-linux-gnu-g++

sudo apt install -y gdb

echo "Building gem5 for ALL targets..."
scons build/ALL/gem5.opt -j$(nproc)

echo "Build complete. Binary located at: build/ALL/gem5.opt"
