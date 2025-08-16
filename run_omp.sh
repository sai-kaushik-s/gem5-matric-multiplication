#!/bin/bash

clock_frequencies=("600MHz" "800MHz" "1GHz" "1.2GHz" "1.4GHz" "1.6GHz" "1.8GHz" "2GHz" "2.2GHz" "2.4GHz" "2.6GHz" "2.8GHz" "3GHz" "3.2GHz" "3.3GHz")
memory_channels=("single-ddr3-1600" "single-ddr3-2133" "single-ddr4-2400" "dual-ddr3-1600" "dual-ddr3-2133" "dual-ddr4-2400")
cache_hierarchies=("no-cache" "private-l1" "private-l1-private-l2" "private-l1-private-l2-walk" "private-l1-shared-l2")
number_of_cores=(2 4 6 8)
isas=("x86" "arm" "riscv")
cpu_types=("timing" "atomic" "o3" "minor")

GEM5_EXEC="./gem5/build/ALL/gem5.opt"
CONFIG_SCRIPT="src/matrix_multiplication.py"
BASE_OUTPUT_DIR="output"

BASE_FREQ="1.4GHz"
BASE_CORES=4
BASE_CACHE="private-l1-private-l2"
BASE_MEM="dual-ddr3-1600"
BASE_ISA="x86"
BASE_BINARY="bin/matrix_multiplication_omp.x86"
BASE_TYPE="timing"

mkdir -p "$BASE_OUTPUT_DIR"

echo "--- RUNNING EXPERIMENT 1: VARYING CLOCK FREQUENCY ---"
for freq in "${clock_frequencies[@]}"; do
    output_dir="${BASE_OUTPUT_DIR}/clock_frequency/${freq}"
    echo "  Running with: Frequency=${freq}"
    $GEM5_EXEC -d "$output_dir" "$CONFIG_SCRIPT" \
        -f "$freq" \
        -i "$BASE_ISA" \
        -n "$BASE_CORES" \
        -c "$BASE_CACHE" \
        -m "$BASE_MEM" \
        -t "$BASE_TYPE" \
        -b "$BASE_BINARY"
done

echo "--- COMPLETE EXPERIMENT 1: VARYING CLOCK FREQUENCY ---"

echo "--- RUNNING EXPERIMENT 2: VARYING MEMORY CHANNEL ---"
for mem in "${memory_channels[@]}"; do
    output_dir="${BASE_OUTPUT_DIR}/memory_channel/${mem}"
    echo "  Running with: Memory=${mem}"
    $GEM5_EXEC -d "$output_dir" "$CONFIG_SCRIPT" \
        -f "$BASE_FREQ" \
        -i "$BASE_ISA" \
        -n "$BASE_CORES" \
        -c "$BASE_CACHE" \
        -m "$mem" \
        -t "$BASE_TYPE" \
        -b "$BASE_BINARY"
done
echo "--- COMPLETE EXPERIMENT 2: VARYING MEMORY CHANNEL ---"

echo "--- RUNNING EXPERIMENT 3: VARYING CACHE HIERARCHY ---"
for cache in "${cache_hierarchies[@]}"; do
    output_dir="${BASE_OUTPUT_DIR}/cache_hierarchy/${cache}"
    echo "  Running with: Cache=${cache}"
    $GEM5_EXEC -d "$output_dir" "$CONFIG_SCRIPT" \
        -f "$BASE_FREQ" \
        -i "$BASE_ISA" \
        -n "$BASE_CORES" \
        -c "$cache" \
        -m "$BASE_MEM" \
        -t "$BASE_TYPE" \
        -b "$BASE_BINARY"
done
echo "--- COMPLETE EXPERIMENT 3: VARYING CACHE HIERARCHY ---"

echo "--- RUNNING EXPERIMENT 4: VARYING NUMBER OF CORES ---"
for cores in "${number_of_cores[@]}"; do
    output_dir="${BASE_OUTPUT_DIR}/num_cores/${cores}-cores"
    echo "  Running with: Cores=${cores}"
    $GEM5_EXEC -d "$output_dir" "$CONFIG_SCRIPT" \
        -f "$BASE_FREQ" \
        -i "$BASE_ISA" \
        -n "$cores" \
        -c "$BASE_CACHE" \
        -m "$BASE_MEM" \
        -t "$BASE_TYPE" \
        -b "$BASE_BINARY"
done
echo "--- COMPLETE EXPERIMENT 4: VARYING NUMBER OF CORES ---"

echo "--- RUNNING EXPERIMENT 5: VARYING CPU TYPE ---"
for cpu in "${cpu_types[@]}"; do
    output_dir="${BASE_OUTPUT_DIR}/cpu_type/${cpu}"
    echo "  Running with: CPU Type=${cpu}"
    $GEM5_EXEC -d "$output_dir" "$CONFIG_SCRIPT" \
        -f "$BASE_FREQ" \
        -i "$BASE_ISA" \
        -n "$BASE_CORES" \
        -c "$BASE_CACHE" \
        -m "$BASE_MEM" \
        -t "$cpu" \
        -b "$BASE_BINARY"
done
echo "--- COMPLETE EXPERIMENT 5: VARYING CPU TYPE ---"

echo "--- RUNNING EXPERIMENT 6: VARYING ISA ---"
for isa in "${isas[@]}"; do
    if [ "$isa" == "arm" ]; then
        BINARY="bin/matrix_multiplication_omp.arm"
    elif [ "$isa" == "riscv" ]; then
        BINARY="bin/matrix_multiplication_omp.riscv"
    else
        BINARY="bin/matrix_multiplication_omp.x86"
    fi
    if [ ! -f "$BINARY" ]; then
        echo "  WARNING: Binary for ${isa} not found at ${BINARY}. Skipping."
        continue
    fi
    output_dir="${BASE_OUTPUT_DIR}/isa/${isa}"
    echo "  Running with: ISA=${isa}, Binary=${BINARY}"
    $GEM5_EXEC -d "$output_dir" "$CONFIG_SCRIPT" \
        -f "$BASE_FREQ" \
        -i "$isa" \
        -n "$BASE_CORES" \
        -c "$BASE_CACHE" \
        -m "$BASE_MEM" \
        -t "$BASE_TYPE" \
        -b "$BINARY"
done
echo "--- COMPLETE EXPERIMENT 6: VARYING ISA ---"
