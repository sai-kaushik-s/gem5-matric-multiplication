# Copyright (c) 2021 The Regents of the University of California
# All rights reserved.
#
# Redistribution and use in source and binary forms, with or without
# modification, are permitted provided that the following conditions are
# met: redistributions of source code must retain the above copyright
# notice, this list of conditions and the following disclaimer;
# redistributions in binary form must reproduce the above copyright
# notice, this list of conditions and the following disclaimer in the
# documentation and/or other materials provided with the distribution;
# neither the name of the copyright holders nor the names of its
# contributors may be used to endorse or promote products derived from
# this software without specific prior written permission.
#
# THIS SOFTWARE IS PROVIDED BY THE COPYRIGHT HOLDERS AND CONTRIBUTORS
# "AS IS" AND ANY EXPRESS OR IMPLIED WARRANTIES, INCLUDING, BUT NOT
# LIMITED TO, THE IMPLIED WARRANTIES OF MERCHANTABILITY AND FITNESS FOR
# A PARTICULAR PURPOSE ARE DISCLAIMED. IN NO EVENT SHALL THE COPYRIGHT
# OWNER OR CONTRIBUTORS BE LIABLE FOR ANY DIRECT, INDIRECT, INCIDENTAL,
# SPECIAL, EXEMPLARY, OR CONSEQUENTIAL DAMAGES (INCLUDING, BUT NOT
# LIMITED TO, PROCUREMENT OF SUBSTITUTE GOODS OR SERVICES; LOSS OF USE,
# DATA, OR PROFITS; OR BUSINESS INTERRUPTION) HOWEVER CAUSED AND ON ANY
# THEORY OF LIABILITY, WHETHER IN CONTRACT, STRICT LIABILITY, OR TORT
# (INCLUDING NEGLIGENCE OR OTHERWISE) ARISING IN ANY WAY OUT OF THE USE
# OF THIS SOFTWARE, EVEN IF ADVISED OF THE POSSIBILITY OF SUCH DAMAGE.

from argparse import ArgumentParser

import m5
from m5.objects import (
    System,
    SrcClockDomain,
    VoltageDomain,
    AddrRange,
    MemCtrl,
    SEWorkload,
    Process,
    Root,
    # Import CPU models
    X86AtomicSimpleCPU,
    X86TimingSimpleCPU,
    X86O3CPU,
    RiscvAtomicSimpleCPU,
    RiscvTimingSimpleCPU,
    RiscvO3CPU,
    ArmAtomicSimpleCPU,
    ArmTimingSimpleCPU,
    ArmO3CPU,
    # Import Memory models
    DDR3_1600_8x8,
    DDR3_2133_8x8,
    DDR4_2400_8x8,
)

# Import the cache, crossbar, and other required objects from their specific modules
from m5.objects.Cache import Cache
from m5.objects.XBar import SystemXBar, L2XBar
from m5.util import fatal


# --- Custom Cache Class Definitions ---


class L1Cache(Cache):
    """Simple L1 Cache with default values"""

    assoc = 2
    tag_latency = 2
    data_latency = 2
    response_latency = 2
    mshrs = 4
    tgts_per_mshr = 20

    def __init__(self, options=None):
        super().__init__()
        pass

    def connectBus(self, bus):
        """Connect this cache to a memory-side bus"""
        self.mem_side = bus.cpu_side_ports

    def connectCPU(self, cpu):
        """Connect this cache's port to a CPU-side port
        This must be defined in a subclass"""
        raise NotImplementedError


class L1ICache(L1Cache):
    """Simple L1 instruction cache with default values"""

    size = "16KiB"

    def __init__(self, size=None):
        super().__init__()
        if size:
            self.size = size

    def connectCPU(self, cpu):
        """Connect this cache's port to a CPU icache port"""
        self.cpu_side = cpu.icache_port


class L1DCache(L1Cache):
    """Simple L1 data cache with default values"""

    size = "64KiB"

    def __init__(self, size=None):
        super().__init__()
        if size:
            self.size = size

    def connectCPU(self, cpu):
        """Connect this cache's port to a CPU dcache port"""
        self.cpu_side = cpu.dcache_port


class L2Cache(Cache):
    """Simple L2 Cache with default values"""

    size = "256KiB"
    assoc = 8
    tag_latency = 20
    data_latency = 20
    response_latency = 20
    mshrs = 20
    tgts_per_mshr = 12

    def __init__(self, size=None):
        super().__init__()
        if size:
            self.size = size

    def connectCPUSideBus(self, bus):
        self.cpu_side = bus.mem_side_ports

    def connectMemSideBus(self, bus):
        self.mem_side = bus.cpu_side_ports


# --- Argument Parsing ---
parser = ArgumentParser(
    description="A script to run a gem5 simulation with configurable components."
)

parser.add_argument(
    "-t",
    "--cpu-type",
    type=str,
    choices=("atomic", "timing", "o3"),
    required=True,
    help="The type of CPU to use.",
)

parser.add_argument(
    "-f",
    "--clock-frequency",
    type=str,
    default="1GHz",
    help="The clock frequency of the processor.",
)

parser.add_argument(
    "-i",
    "--isa",
    type=str,
    choices=("x86", "riscv", "arm"),
    required=True,
    help="The instruction set architecture of the processor.",
)

parser.add_argument(
    "-b",
    "--binary",
    type=str,
    required=True,
    help="The path to the binary to execute.",
)

parser.add_argument(
    "-c",
    "--cache-hierarchy",
    type=str,
    choices=(
        "no-cache",
        "private-l1",
        "private-l1-private-l2",
        "private-l1-shared-l2",
    ),
    required=True,
    help="The cache hierarchy to use.",
)

parser.add_argument(
    "-n",
    "--num-cores",
    type=int,
    required=True,
    help="The number of cores in the processor.",
)

parser.add_argument(
    "-m",
    "--memory-channel",
    type=str,
    choices=(
        "single-ddr3-1600",
        "single-ddr3-2133",
        "single-ddr4-2400",
        "dual-ddr3-1600",
        "dual-ddr3-2133",
        "dual-ddr4-2400",
    ),
    required=True,
    help="The memory channel configuration to use.",
)

args = parser.parse_args()

# --- CPU and Memory Class Selection ---

# A mapping from ISA and CPU type to the corresponding gem5 CPU class.
cpu_types = {
    "x86": {
        "atomic": X86AtomicSimpleCPU,
        "timing": X86TimingSimpleCPU,
        "o3": X86O3CPU,
    },
    "riscv": {
        "atomic": RiscvAtomicSimpleCPU,
        "timing": RiscvTimingSimpleCPU,
        "o3": RiscvO3CPU,
    },
    "arm": {
        "atomic": ArmAtomicSimpleCPU,
        "timing": ArmTimingSimpleCPU,
        "o3": ArmO3CPU,
    },
}

# A mapping from memory channel config to the gem5 DRAM interface class.
mem_types = {
    "ddr3-1600": DDR3_1600_8x8,
    "ddr3-2133": DDR3_2133_8x8,
    "ddr4-2400": DDR4_2400_8x8,
}

# Select the CPU and Memory classes based on arguments
CPUClass = cpu_types[args.isa][args.cpu_type]
mem_config_parts = args.memory_channel.split("-")
num_mem_channels = 1 if mem_config_parts[0] == "single" else 2
mem_type_key = "-".join(mem_config_parts[1:])
DRAMClass = mem_types[mem_type_key]


# --- System Setup ---

system = System()
system.clk_domain = SrcClockDomain()
system.clk_domain.clock = args.clock_frequency
system.clk_domain.voltage_domain = VoltageDomain()

# Configure memory system
system.mem_mode = "timing" if args.cpu_type != "atomic" else "atomic"
mem_size = "2GiB"  # Default memory size
system.mem_ranges = [AddrRange(mem_size)]

# Create the main memory bus
system.membus = SystemXBar()

# Create CPUs and connect them to the system
system.cpu = [CPUClass() for i in range(args.num_cores)]

# --- Cache Hierarchy Configuration ---

if args.cache_hierarchy == "no-cache":
    # Connect CPU ports directly to the memory bus
    for cpu in system.cpu:
        cpu.icache_port = system.membus.cpu_side_ports
        cpu.dcache_port = system.membus.cpu_side_ports

elif args.cache_hierarchy == "private-l1":
    # Each CPU has its own private L1 caches
    for cpu in system.cpu:
        cpu.icache = L1ICache(size="32KiB")
        cpu.dcache = L1DCache(size="32KiB")
        cpu.icache.connectCPU(cpu)
        cpu.dcache.connectCPU(cpu)
        cpu.icache.connectBus(system.membus)
        cpu.dcache.connectBus(system.membus)

elif args.cache_hierarchy == "private-l1-shared-l2":
    # Create a shared L2 cache and a bus for it
    system.l2bus = L2XBar()
    system.l2cache = L2Cache(size="2MiB")
    system.l2cache.connectCPUSideBus(system.l2bus)
    system.l2cache.connectMemSideBus(system.membus)

    # Each CPU has private L1 caches connected to the shared L2 bus
    for cpu in system.cpu:
        cpu.icache = L1ICache(size="32KiB")
        cpu.dcache = L1DCache(size="32KiB")
        cpu.icache.connectCPU(cpu)
        cpu.dcache.connectCPU(cpu)
        cpu.icache.connectBus(system.l2bus)
        cpu.dcache.connectBus(system.l2bus)

elif args.cache_hierarchy == "private-l1-private-l2":
    # Each CPU has its own private L1 and L2 caches
    for cpu in system.cpu:
        # Private L1 Caches
        cpu.icache = L1ICache(size="32KiB")
        cpu.dcache = L1DCache(size="32KiB")
        cpu.icache.connectCPU(cpu)
        cpu.dcache.connectCPU(cpu)

        # Private L2 Cache and Bus
        cpu.l2bus = L2XBar()
        cpu.l2cache = L2Cache(size="256KiB")
        cpu.icache.connectBus(cpu.l2bus)
        cpu.dcache.connectBus(cpu.l2bus)
        cpu.l2cache.connectCPUSideBus(cpu.l2bus)
        cpu.l2cache.connectMemSideBus(system.membus)

else:
    fatal(f"Unknown cache hierarchy: {args.cache_hierarchy}")


# --- Common Connections ---

# Connect PIO and interrupt ports for each CPU
for cpu in system.cpu:
    cpu.createInterruptController()
    # For x86, connect the local APIC to the memory bus
    if args.isa == "x86":
        cpu.interrupts[0].pio = system.membus.mem_side_ports
        cpu.interrupts[0].int_requestor = system.membus.cpu_side_ports
        cpu.interrupts[0].int_responder = system.membus.mem_side_ports

# Connect a special port for memory access for functional purposes
system.system_port = system.membus.cpu_side_ports


# --- Memory Controller Configuration ---

# Setup memory controllers based on the number of channels
system.mem_ctrls = [MemCtrl() for i in range(num_mem_channels)]
interleaving_bits = (num_mem_channels).bit_length() - 1

for i, ctrl in enumerate(system.mem_ctrls):
    ctrl.dram = DRAMClass()
    # For interleaved memory, you must provide the start address along with the
    # size and interleaving parameters.
    ctrl.dram.range = AddrRange(
        start=system.mem_ranges[0].start,
        size=mem_size,
        intlvHighBit=6,  # Start interleaving after the 64-byte offset
        intlvBits=interleaving_bits,
        intlvMatch=i,
    )
    ctrl.port = system.membus.mem_side_ports


# --- Workload and Process Setup ---

# Set the workload for the system.
# init_compatible will automatically select the correct ISA-specific loader
system.workload = SEWorkload.init_compatible(args.binary)

# Create a process for the binary to run
process = Process()
process.cmd = [args.binary]

# Assign the process to all CPUs and create threads
for cpu in system.cpu:
    cpu.workload = process
    cpu.createThreads()


# --- Simulation Execution ---

root = Root(full_system=False, system=system)
m5.instantiate()

print("Beginning simulation!")
exit_event = m5.simulate()

print(f"Exiting @ tick {m5.curTick()} because {exit_event.getCause()}")
