g++ -static -static-libgcc -I ./gem5/include -o bin/matrix_multiplication.x86 src/matrix_multiplication.cpp ./gem5/util/m5/build/x86/out/libm5.a
aarch64-linux-gnu-g++ -static -I ./gem5/include -o bin/matrix_multiplication.arm src/matrix_multiplication.cpp ./gem5/util/m5/build/arm64/out/libm5.a
riscv64-linux-gnu-g++ -static -I ./gem5/include -o bin/matrix_multiplication.riscv src/matrix_multiplication.cpp ./gem5/util/m5/build/riscv/out/libm5.a
g++ -static -static-libgcc -I ./gem5/include -o bin/matrix_multiplication_omp.x86 src/matrix_multiplication_omp.cpp ./gem5/util/m5/build/x86/out/libm5.a -fopenmp
aarch64-linux-gnu-g++ -static -I ./gem5/include -o bin/matrix_multiplication_omp.arm src/matrix_multiplication_omp.cpp ./gem5/util/m5/build/arm64/out/libm5.a -fopenmp
riscv64-linux-gnu-g++ -static -I ./gem5/include -o bin/matrix_multiplication_omp.riscv src/matrix_multiplication_omp.cpp ./gem5/util/m5/build/riscv/out/libm5.a -fopenmp