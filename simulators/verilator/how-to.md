# Verilator 5.054

Verilator supplies the reference for both [tracks](../../RULES.md). The `upstream/` submodule pins [v5.054](https://github.com/verilator/verilator/tree/bbb60a403932a9f695cb6ff001ceb73de6ad9234) (LGPL-3.0 or Artistic-2.0). Use the same revision for every sample.

## Build the simulator

Follow [Get the sources](../../README.md#get-the-sources). Use the [round toolchain](../../TOOLCHAIN.md) with Clang 22.1.2 on `PATH`. Verilator requires Autoconf, Flex, Bison, GNU Make, Perl, Python and a C++ compiler. The host needs zlib and Zstandard development headers.

From the benchmark root, build the optimized compiler in place.

```sh
export VERILATOR_ROOT="$PWD/simulators/verilator/upstream"
export CCACHE_DISABLE=1
(
  cd "$VERILATOR_ROOT"
  taskset -c 0-7 autoconf
  taskset -c 0-7 env CC=clang CXX=clang++ ./configure
  taskset -c 0-7 make -C src -j8 opt
  bin/verilator --version
)
```

Check for `Verilator 5.054`. The [runner](../../scripts/benchmark.py) selects this checkout by absolute path even when another Verilator is on `PATH`.

## Build and run XiangShan

Run the shared [elaboration commands](../../README.md#reproduce-the-round) through `ulimit`. To establish only the two untimed Verilator references, run the following from the benchmark root.

```sh
python3 scripts/benchmark.py --sample validation --engine verilator --track batch
python3 scripts/benchmark.py --sample validation --engine verilator --track iterative
```

For a complete interleaved round from scratch, use the [full command](../../README.md#reproduce-the-round) with an unused output directory. If you ran the two commands above, add the other engine with `python3 scripts/benchmark.py --sample validation --engine grhsim`, then [run samples 1–3](../../README.md#reproduce-the-round).

The runner invokes the Difftest `emu` target in a fresh build directory with `-j8` for every sample. The [pinned makefile](https://github.com/OpenXiangShan/difftest/blob/ffc83021e3b3ea18139b93717468c96689ff1ff2/verilator.mk) passes split SystemVerilog to Verilator with `--assert --x-assign unique`, the default randomization defines and `--no-timing`. Clang++ compiles the hot C++17 model with `-O3 -march=native -fno-strict-aliasing -fno-slp-vectorize` and the cold model with `-O0`. PGO, object caching, tracing, coverage and snapshots are off.

| Track | Difftest setting | Execution |
| --- | --- | --- |
| Batch regression | `EMU_THREADS=0` | Eight independent single-thread processes, one per CPU 0–7 |
| Iterative development | `EMU_THREADS=8` | One model with `--threads 8 --threads-dpi all` on CPUs 0–7 |

## Check the reference

Every process runs `emu -s 1 -i "$NOOP_HOME/ready-to-run/coremark-2-iteration.bin" --diff "$NOOP_HOME/ready-to-run/riscv64-nemu-interpreter-so"`. Difftest runs from reset to CoreMark completion. Check the selected NEMU path, `Difftest enabled.`, a single `HIT GOOD TRAP`, successful exit and no mismatch in each host log.

The [UART patch](../../scripts/uart.patch) applies to a temporary copy of the emulator sources. It sends the exact bytes from [`step_uart()`](https://github.com/OpenXiangShan/difftest/blob/ffc83021e3b3ea18139b93717468c96689ff1ff2/src/test/csrc/emu/simulator.h#L106-L116) to a dedicated file descriptor. The runner checks each `.uart` against worker 0 of that track's Verilator validation. It compares the [post-reset `Guest cycle spent` counter](https://github.com/OpenXiangShan/difftest/blob/ffc83021e3b3ea18139b93717468c96689ff1ff2/src/test/csrc/emu/emu.cpp#L295-L354) separately. A discrepancy stops the round.

For example, inspect the first batch in the default output directory.

```sh
batch=.work/round/validation/batch/verilator
grep -Eh 'reference model|Difftest enabled|HIT GOOD TRAP|Guest cycle spent' "$batch"/*.log
for capture in "$batch"/*.uart; do cmp "$batch/0.uart" "$capture" || exit 1; done
```
