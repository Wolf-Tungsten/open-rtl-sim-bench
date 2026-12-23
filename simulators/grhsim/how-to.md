# GRHSIM 0.3.1

GRHSIM enters **batch regression** and **iterative development**. The [v0.3.1 source](https://github.com/Wolf-Tungsten/grhsim/tree/0697898429dbb7b838cf9f8dfb1f8e2192772096) is MIT licensed and pins [Wolvrix `5543187435`](https://github.com/Wolf-Tungsten/wolvrix/tree/5543187435b6b5b4f1e38cd64a763ae5f0632028) (MulanPSL-2.0). The [round toolchain](../../TOOLCHAIN.md) lists the remaining dependencies and licenses.

## Select Difftest

Keep `designs/xiangshan/difftest` at [`ffc83021e3`](https://github.com/OpenXiangShan/difftest/tree/ffc83021e3b3ea18139b93717468c96689ff1ff2). It generates the Scala gateway, DPI sources and headers used by both engines. Its Makefile has no GRHSIM backend.

Use `simulators/grhsim/difftest` at [`70d5c6fbd6`](https://github.com/OpenXiangShan/difftest/tree/70d5c6fbd6cc00c8405a800ffb62bef3616b84f7) (MulanPSL-2.0) for the GRHSIM C++ host. Its [`grhsim.mk`](https://github.com/OpenXiangShan/difftest/blob/70d5c6fbd6cc00c8405a800ffb62bef3616b84f7/grhsim.mk) supports `EMU_THREADS=8`. The older V3 adapter at `c161b6ee1` rejects nonzero `EMU_THREADS`. The host selection leaves the XiangShan checkout, generated design, reset, memory model and NEMU inputs intact.

## Build the simulator

Start with [Get the sources](../../README.md#get-the-sources). Use Linux, Clang and Clang++ 22.1.2, CMake 3.28.3, Python 3.12 with venv, pip and development headers, GNU Make, hwloc, zlib and Zstandard development headers. The installer fetches its build dependencies and compiles the bindings locally. Ensure the intended Clang is first on `PATH`.

```sh
export GRHSIM_HOME="$PWD/simulators/grhsim/upstream"
export CCACHE_DISABLE=1
taskset -c 0-7 env CMAKE_BUILD_PARALLEL_LEVEL=8 "$GRHSIM_HOME/install.sh"
"$GRHSIM_HOME/bin/grhsim" --version
taskset -c 0-7 make -C "$GRHSIM_HOME" -j8 example
```

Check for `grhsim 0.3.1`. Build [Verilator](../verilator/how-to.md) for the correctness reference. Generate the shared design and run both engines with [Reproduce the round](../../README.md#reproduce-the-round).

## Build and run XiangShan

For validation alone, start with the shared elaboration and run these commands from the benchmark root. Each command runs Verilator first, then GRHSIM.

```sh
ulimit -s 65536
python3 scripts/benchmark.py --sample validation --track batch
python3 scripts/benchmark.py --sample validation --track iterative
```

The two commands build and validate both tracks. Continue with [samples 1–3](../../README.md#reproduce-the-round), each with a fresh build.

The [runner](../../scripts/benchmark.py) calls `make -j8 emu` in the GRHSIM host checkout with `NOOP_HOME` pointing to XiangShan. It passes `GRHSIM=1 CHISEL_TARGET=chirrtl GRHSIM_FIRRTL_LAYERS=Verification.Assert`. GRHSIM reads the same elaboration's `SimTop.fir` with the common Verilog sources. Selecting the assertion layer also enables its parent. The default single-clock adapter evaluates both edges and steps memory and UART between them.

| Track | Difftest setting | Execution |
| --- | --- | --- |
| Batch regression | `EMU_THREADS=0` | Eight copies of the default one-thread model, one per CPU 0–7 |
| Iterative development | `EMU_THREADS=8 GRHSIM_THREADS_DPI=all` | One model with `--threads 8 --threads-dpi all` on CPUs 0–7 |

The C++20 build uses Clang++ with `-O3 -march=native -fno-strict-aliasing -Wno-psabi` and the generated model's precompiled header. Each build includes ingestion, model generation, host and model compilation and linking. No PGO, cached objects, prebuilt models, waveforms, coverage, snapshots or external memory backend are used.

## Check each process

The [Verilator checks](../verilator/how-to.md#check-the-reference) apply unchanged. Each process runs the same `-s 1 -i` image and `--diff` NEMU reference. GRHSIM uses the [same cycle definition](https://github.com/OpenXiangShan/difftest/blob/70d5c6fbd6cc00c8405a800ffb62bef3616b84f7/src/test/csrc/emu/emu.cpp#L296-L345). The [capture patch](../../scripts/uart.patch) isolates guest bytes from diagnostics. The runner rejects any Difftest failure or difference in guest UART bytes or `Guest cycle spent` for the same track.

```sh
for track in batch iterative; do
  base=".work/round/validation/$track"
  grep -Eh 'reference model|Difftest enabled|HIT GOOD TRAP|Guest cycle spent' "$base"/grhsim/*.log
  for capture in "$base"/grhsim/*.uart; do cmp "$base/verilator/0.uart" "$capture" || exit 1; done
done
```
