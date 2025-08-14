import os
from argparse import ArgumentParser

from gem5.components.boards.simple_board import SimpleBoard
from gem5.components.cachehierarchies.classic.no_cache import NoCache
from gem5.components.cachehierarchies.classic.private_l1_cache_hierarchy import (
    PrivateL1CacheHierarchy,
)
from gem5.components.cachehierarchies.classic.private_l1_private_l2_cache_hierarchy import (
    PrivateL1PrivateL2CacheHierarchy,
)
from gem5.components.cachehierarchies.classic.private_l1_private_l2_walk_cache_hierarchy import (
    PrivateL1PrivateL2WalkCacheHierarchy,
)
from gem5.components.cachehierarchies.classic.private_l1_shared_l2_cache_hierarchy import (
    PrivateL1SharedL2CacheHierarchy,
)
from gem5.components.memory.single_channel import (
    SingleChannelDDR3_1600,
    SingleChannelDDR3_2133,
    SingleChannelDDR4_2400,
)
from gem5.components.memory.multi_channel import (
    DualChannelDDR3_1600,
    DualChannelDDR3_2133,
    DualChannelDDR4_2400,
)
from gem5.components.processors.cpu_types import CPUTypes
from gem5.components.processors.simple_processor import SimpleProcessor
from gem5.isas import ISA
from gem5.resources.resource import BinaryResource
from gem5.simulate.simulator import Simulator


parser = ArgumentParser(
    description="A script to run the gem5 boot test. This test boots the "
    "linux kernel."
)

parser.add_argument(
    "-t",
    "--cpu-type",
    type=str,
    choices=(
        "atomic",
        "timing",
        "o3",
        "minor",
        "kvm",
    ),
    required=True,
    help="The type of CPU to use. Default is atomic.",
)

parser.add_argument(
    "-f",
    "--clock-frequency",
    type=str,
    choices=(
        "600MHz",
        "800MHz",
        "1GHz",
        "1.2GHz",
        "1.4GHz",
        "1.6GHz",
        "1.8GHz",
        "2GHz",
        "2.2GHz",
        "2.4GHz",
        "2.6GHz",
        "2.8GHz",
        "3GHz",
        "3.2GHz",
        "3.3GHz",
    ),
    required=True,
    help="The clock frequency of the processor.",
)

parser.add_argument(
    "-i",
    "--isa",
    type=str,
    choices=(
        "x86",
        "riscv",
        "arm",
    ),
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
        "private-l1-private-l2-walk",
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

# Validate and set the Instruction Set Architecture (ISA)
if args.isa == "x86":
    isa = ISA.X86
elif args.isa == "riscv":
    isa = ISA.RISCV
elif args.isa == "arm":
    isa = ISA.ARM
else:
    raise ValueError("Invalid ISA specified.")

# Validate and set the number of cores for the processor
numCores = args.num_cores
if numCores <= 0:
    raise ValueError("Number of cores must be a positive integer.")

# Validate and set the cache hierarchy
if args.cache_hierarchy == "no-cache":
    cacheHierarchy = NoCache()
elif args.cache_hierarchy == "private-l1":
    cacheHierarchy = PrivateL1CacheHierarchy(
        l1d_size="32KiB",
        l1i_size="32KiB",
    )
elif args.cache_hierarchy == "private-l1-private-l2":
    cacheHierarchy = PrivateL1PrivateL2CacheHierarchy(
        l1d_size="32KiB",
        l1i_size="32KiB",
        l2_size="256KiB",
    )
elif args.cache_hierarchy == "private-l1-private-l2-walk":
    cacheHierarchy = PrivateL1PrivateL2WalkCacheHierarchy(
        l1d_size="32KiB",
        l1i_size="32KiB",
        l2_size="256KiB",
    )
elif args.cache_hierarchy == "private-l1-shared-l2":
    cacheHierarchy = PrivateL1SharedL2CacheHierarchy(
        l1d_size="32KiB",
        l1i_size="32KiB",
        l2_size="256KiB",
    )
else:
    raise ValueError("Invalid cache hierarchy specified.")

# Validate and set the memory channel configuration
if args.memory_channel == "single-ddr3-1600":
    memory = SingleChannelDDR3_1600("4GiB")
elif args.memory_channel == "single-ddr3-2133":
    memory = SingleChannelDDR3_2133("4GiB")
elif args.memory_channel == "single-ddr4-2400":
    memory = SingleChannelDDR4_2400("4GiB")
elif args.memory_channel == "dual-ddr3-1600":
    memory = DualChannelDDR3_1600("4GiB")
elif args.memory_channel == "dual-ddr3-2133":
    memory = DualChannelDDR3_2133("4GiB")
elif args.memory_channel == "dual-ddr4-2400":
    memory = DualChannelDDR4_2400("4GiB")
else:
    raise ValueError("Invalid memory channel specified.")

# Validate and set the clock frequency
clockFrequency = args.clock_frequency

# Validate and set the binary to execute
binaryPath = args.binary
if not os.path.isfile(binaryPath):
    raise ValueError(f"The specified binary does not exist: {binaryPath}.")

# Validate and set the cpu type
if args.cpu_type == "atomic":
    cpuType = CPUTypes.ATOMIC
elif args.cpu_type == "timing":
    cpuType = CPUTypes.TIMING
elif args.cpu_type == "o3":
    cpuType = CPUTypes.O3
elif args.cpu_type == "minor":
    cpuType = CPUTypes.MINOR
elif args.cpu_type == "kvm":
    cpuType = CPUTypes.KVM
else:
    raise ValueError("Invalid CPU type specified.")
processor = SimpleProcessor(cpu_type=cpuType, num_cores=numCores, isa=isa)

# Setup the board with the specified parameters
board = SimpleBoard(
    clk_freq=clockFrequency,
    processor=processor,
    memory=memory,
    cache_hierarchy=cacheHierarchy,
)
board.set_se_binary_workload(BinaryResource(binaryPath))

# Simulate the board with the specified parameters
simulator = Simulator(board=board)
simulator.run()
