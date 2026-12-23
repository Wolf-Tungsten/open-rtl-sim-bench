# Verilator how-to

## Leaderboard tracks

This entry supports both tracks in the [benchmark rules](../../RULES.md).

- **Batch regression** uses a Verilator executable built with `EMU_THREADS=0`. Launch eight independent copies at once, each pinned to one of the eight CPUs assigned by the round. Each copy uses the same CoreMark image and Difftest reference.
- **Iterative development** uses an executable built with `EMU_THREADS=8`. One process uses the full eight-CPU allocation to run that same image.

The runs and builds below use the round's pinned design and workload. Follow the rules for affinity, clean builds, correctness evidence, and timing.

## Pinned sources and prerequisites

The `upstream/` submodule pins [Verilator 5.054](https://github.com/verilator/verilator/tree/v5.054) at commit `bbb60a403932a9f695cb6ff001ceb73de6ad9234`. We select the latest stable release at the start of each round. To reproduce a round, use its recorded submodule commit. XiangShan pins Mill 0.12.17 in `.mill-version` and supplies the [CoreMark image and NEMU reference](../../RULES.md#2-what-stays-fixed).

Build locally with the pinned Verilator source and an open-source host toolchain. The Verilator build requires Autoconf, Make, a C++ compiler, Flex, and Bison. XiangShan's native build also requires Java, Mill 0.12.17, and a C++ toolchain. Use host-installed tools and record the exact Java and compiler versions, public sources, and licenses for the round. Do not use a container or prebuilt Verilator executable.

## Initialize sources and build Verilator

From the root of the benchmark checkout, initialize the pinned source trees and XiangShan dependencies.

```sh
git submodule update --init designs/xiangshan simulators/verilator/upstream
export REPO_ROOT="$(pwd)"
export NOOP_HOME="$REPO_ROOT/designs/xiangshan"
make -C "$NOOP_HOME" init
```

Build Verilator from its checked-out source. This run-in-place installation keeps the generated executable in the submodule working tree and does not require a system-wide install.

```sh
cd "$REPO_ROOT/simulators/verilator/upstream"
autoconf
export VERILATOR_ROOT="$PWD"
./configure
make -j8
export VERILATOR="$VERILATOR_ROOT/bin/verilator"
"$VERILATOR" --version
```

## Build and run the batch track

Build the single-threaded simulation executable from source. `IN_XSDEV_DOCKER=y` tells the pinned XiangShan Makefile to run its build recipe directly in the current host environment.

```sh
make -C "$NOOP_HOME" clean
make -C "$NOOP_HOME" emu \
  IN_XSDEV_DOCKER=y \
  VERILATOR="$VERILATOR" \
  CONFIG=DefaultConfig NUM_CORES=1 EMU_THREADS=0 DISABLE_PERF=1 \
  -j8
```

Run this command eight times concurrently, once per assigned logical CPU. Use a distinct CPU affinity for each process and retain each process's complete stdout and stderr. Replace `CPU_ID` with one of the CPU IDs published for the round.

```sh
taskset -c "$CPU_ID" "$NOOP_HOME/build/emu" -s 1 \
  -i "$NOOP_HOME/ready-to-run/coremark-2-iteration.bin" \
  --diff "$NOOP_HOME/ready-to-run/riscv64-nemu-interpreter-so"
```

## Build and run the iterative track

Build a separate eight-thread executable from source.

```sh
make -C "$NOOP_HOME" clean
make -C "$NOOP_HOME" emu \
  IN_XSDEV_DOCKER=y \
  VERILATOR="$VERILATOR" \
  CONFIG=DefaultConfig NUM_CORES=1 EMU_THREADS=8 DISABLE_PERF=1 \
  -j8
```

Run one process with affinity to all eight logical CPUs assigned by the round. Replace `CPU_SET` with that published set.

```sh
taskset -c "$CPU_SET" "$NOOP_HOME/build/emu" -s 1 \
  -i "$NOOP_HOME/ready-to-run/coremark-2-iteration.bin" \
  --diff "$NOOP_HOME/ready-to-run/riscv64-nemu-interpreter-so"
```

## Check the reference run

The `-s 1` flag sets the seed for the Verilator reference runs. Other simulators may omit it or use a different seed. For each process, keep the following evidence for the [three correctness checks](../../RULES.md#3-pass-the-correctness-gate).

1. Confirm that Difftest checked execution against NEMU through CoreMark completion. The reference log normally shows `Difftest enabled.` and `HIT GOOD TRAP` with no mismatches.
2. Capture the bytes emitted by [`step_uart()`](https://github.com/OpenXiangShan/difftest/blob/ffc83021e3b3ea18139b93717468c96689ff1ff2/src/test/csrc/emu/simulator.h#L106-L116) in a separate file for each process. Host messages can share stdout, so a full console log can contain extra text. Use `cmp reference.uart candidate.uart` to compare the two guest captures byte for byte.
3. Read the numeric value of `Guest cycle spent` in the emulator summary. The [emulator counter](https://github.com/OpenXiangShan/difftest/blob/ffc83021e3b3ea18139b93717468c96689ff1ff2/src/test/csrc/emu/emu.cpp#L295-L354) advances once per simulated cycle after reset. Ignore digit grouping and the seed printed on the same line. Use the same count for throughput.

Check that the reference runs agree before timing any candidates. These commands have yet to be validated on the designated benchmark host.
