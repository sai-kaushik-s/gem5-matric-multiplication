#!/bin/bash

clock_frequencies=("600MHz" "800MHz" "1GHz" "1.2GHz" "1.4GHz" "1.6GHz" "1.8GHz" "2GHz" "2.2GHz" "2.4GHz" "2.6GHz" "2.8GHz" "3GHz" "3.2GHz" "3.3GHz")
isas=("x86" "arm" "riscv")
number_of_cores=(1 2 4 8)
cache_hierarchies=("no-cache" "two-cache")
memory_channels=("single-ddr3-1600" "single-ddr3-2133" "single-ddr4-2400" "dual-ddr3-1600" "dual-ddr3-2133" "dual-ddr4-2400")

GEM5_EXEC="./gem5/build/ALL/gem5.opt"
SCRIPT="src/matrix_multiplication.py"
BASE_OUTPUT_DIR="output"

for isa in "${isas[@]}"; do

    if [ "$isa" == "arm" ]; then
        BINARY="bin/matrix_multiplication_arm"
    elif [ "$isa" == "riscv" ]; then
        BINARY="bin/matrix_multiplication_riscv"
    else
        BINARY="bin/matrix_multiplication"
    fi

    for freq in "${clock_frequencies[@]}"; do
        for cores in "${number_of_cores[@]}"; do
            for cache in "${cache_hierarchies[@]}"; do
                for mem in "${memory_channels[@]}"; do

                    output_dir="${BASE_OUTPUT_DIR}/${isa}_${freq}_${cores}_${cache}_${mem}"
                    echo "Running with -f $freq -i $isa -n $cores -c $cache -m $mem -b $BINARY -> $output_dir"
                    
                    $GEM5_EXEC -d "$output_dir" "$SCRIPT" -f "$freq" -i "$isa" -n "$cores" -c "$cache" -m "$mem" -b "$BINARY"
                done
            done
        done
    done
done
