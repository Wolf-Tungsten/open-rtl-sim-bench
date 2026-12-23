# Open RTL Simulator Benchmark

Large language models are becoming part of the chip design workflow, helping engineers write RTL and generate tests faster. For complex designs, RTL simulation is already a major bottleneck. The time it takes to verify a change often sets the pace of the entire design cycle.

We expect the demand for faster feedback to drive a surge in new RTL simulators. We built **Open RTL Simulator Benchmark** to help engineers find open-source simulators that combine speed and reliability on real-world designs.

We require every simulator to **run XiangShan with Difftest enabled**. This means simulating a complex, out-of-order RISC-V processor while Difftest checks its architectural state against the NEMU reference model. We believe simulators that clear this bar can meet the demands of industrial RTL verification.

Each CoreMark run must **pass Difftest** and match Verilator's **final UART output** and **simulated cycle count**. Engines can use different random number generators and seeds. Simulators without a seed option are welcome. We pin each simulator as a Git submodule and require the entire toolchain, including any C++ compiler, to be open source.

[Benchmark rules](RULES.md) · [Submit a simulator](CONTRIBUTING.md#submit-a-simulator) · [Question a published result](CONTRIBUTING.md#question-a-published-result) · [Source pins](.gitmodules)

## Leaderboards

**Round 1 · local results, December 23, 2026.** Verilator 5.054 and GRHSIM 0.3.1 both pass on a Ryzen 9 7950X3D with CPUs 0–7 (eight physical cores). See the [host configuration, sample data and logs](results/README.md).

Both tracks use the same two-iteration CoreMark image and the same eight logical CPUs. Each process simulates one XiangShan core with its own Difftest reference.

### Batch regression · 8 processes × 1 thread

**How much work can a regression server finish in a given time?** Verification teams run independent simulations in parallel against a shared build. To measure that throughput with a fixed workload, we launch eight single-threaded processes together. Each runs a fresh copy of the same CoreMark image. We divide their combined guest cycles by the time from the first launch to the last exit.

| Rank | Simulator at commit | Aggregate cycles/s ↑ | Speedup | Batch time (s) ↓ | RTL compile (s) ↓ | Compile speedup | Evidence |
| ---: | --- | ---: | ---: | ---: | ---: | ---: | --- |
| 1 | GRHSIM 0.3.1 `0697898429` | 35,819 (35,707–35,831) | 6.47× | 65.882 (65.859–66.087) | 362.168 (362.079–363.318) | 1.34× | [Runs and logs](results/grhsim/README.md#batch-regression) |
| 2 | Verilator 5.054 `bbb60a4039` | 5,540 (5,536–5,564) | 1.00× | 425.946 (424.123–426.276) | 483.615 (482.865–483.984) | 1.00× | [Runs and logs](results/verilator/README.md#batch-regression) |

### Iterative development · 1 process × 8 threads

**How long does an engineer wait for feedback after an RTL edit?** The next edit often depends on the outcome of one test. Here, eight simulation threads work together in a single process to finish one CoreMark run. We measure the time to build the updated design and the time to run it separately.

| Rank | Simulator at commit | Cycles/s ↑ | Speedup | Run time (s) ↓ | RTL compile (s) ↓ | Compile speedup | Evidence |
| ---: | --- | ---: | ---: | ---: | ---: | ---: | --- |
| 1 | GRHSIM 0.3.1 `0697898429` | 22,683 (22,636–22,771) | 7.24× | 13.004 (12.954–13.032) | 401.878 (400.042–402.350) | 1.29× | [Runs and logs](results/grhsim/README.md#iterative-development) |
| 2 | Verilator 5.054 `bbb60a4039` | 3,133 (3,122–3,148) | 1.00× | 94.157 (93.709–94.490) | 519.625 (519.103–534.445) | 1.00× | [Runs and logs](results/verilator/README.md#iterative-development) |

We rank simulators by median cycles per wall-clock second in each track. We report build time, simulation time and throughput as medians with ranges over three samples. Both speedups use Verilator in the same track and round as the baseline.

Each track reports the time to turn RTL into a runnable simulation binary using up to eight logical CPUs. An interpreter with no separate compilation step receives `N/A`. See the [timing rules](RULES.md#4-measure-and-rank).

## Keeping results comparable

We track [XiangShan mainline](https://github.com/OpenXiangShan/XiangShan), currently `kunminghu-v3`, and select the [latest stable Verilator release](https://github.com/verilator/verilator/tree/stable) at the start of each round. We periodically refresh the workload and look for faster CPUs. Each round pins exact source revisions. When the design, workload, Verilator release, or platform changes, we rebuild and retest **every entry** in each track it supports on the same machine under the same conditions.

Each commit on `main` includes results from only the latest published round. Browse the [history of `main`](https://github.com/Wolf-Tungsten/open-rtl-sim-bench/commits/main/) to see earlier leaderboards and their supporting data.

## Get the sources

```sh
git clone https://github.com/Wolf-Tungsten/open-rtl-sim-bench.git
cd open-rtl-sim-bench
git submodule update --init
git submodule update --init --recursive simulators/grhsim/upstream
export NOOP_HOME="$PWD/designs/xiangshan"
make -C "$NOOP_HOME" init
```

The final command initializes the dependencies selected by the pinned XiangShan revision, including Difftest and the ready-to-run images. These steps prepare the source tree without building a simulator or starting a benchmark.

| Component | Pinned source | Role |
| --- | --- | --- |
| XiangShan `kunminghu-v3` | [`111107722f`](https://github.com/OpenXiangShan/XiangShan/tree/111107722fb71aede19ef2195212f5605a296b2f) | Pinned first-round Kunminghu V3 `DefaultConfig` design |
| Difftest | [`ffc83021e3`](https://github.com/OpenXiangShan/difftest/tree/ffc83021e3b3ea18139b93717468c96689ff1ff2) | Shared Scala gateway and generated DPI interface, Verilator host |
| ready-to-run | [`86874aec87`](https://github.com/OpenXiangShan/ready-to-run/tree/86874aec87c2528a17bb45de431bed7d4e9ab9ce) | CoreMark binary and NEMU reference library |
| Verilator 5.054 | [`bbb60a4039`](https://github.com/verilator/verilator/tree/bbb60a403932a9f695cb6ff001ceb73de6ad9234) | [Reference simulator and local build guide](simulators/verilator/how-to.md) |
| GRHSIM 0.3.1 | [`0697898429`](https://github.com/Wolf-Tungsten/grhsim/tree/0697898429dbb7b838cf9f8dfb1f8e2192772096) | [Batch and iterative build guide](simulators/grhsim/how-to.md) |
| GRHSIM Difftest host | [`70d5c6fbd6`](https://github.com/OpenXiangShan/difftest/tree/70d5c6fbd6cc00c8405a800ffb62bef3616b84f7) | C++ adapter with native single-thread and multi-thread GRHSIM support |

## Reproduce the round

Start with a fresh checkout and the sources above. Build [Verilator](simulators/verilator/how-to.md) and [GRHSIM](simulators/grhsim/how-to.md) from source. Use a Linux host with CPUs 0–7 available, sufficient memory for Kunminghu V3, Clang 22.1.2, JDK 17, Mill 0.12.17, Python 3.11 or newer, GNU Make, GNU time, patch and taskset.

From the repository root, elaborate once for both simulators. XiangShan's `sim-verilog` target emits the FIRRTL, split SystemVerilog and matching Difftest sources together. Use an empty `build/` directory in XiangShan because changes to the configuration flags alone do not trigger regeneration. The flag `IN_XSDEV_DOCKER=y` bypasses the Makefile's container launcher and runs the recipe directly on the host.

```sh
export NOOP_HOME="$PWD/designs/xiangshan"
export JAVA_HOME=/usr/lib/jvm/java-17-openjdk-amd64
export PATH="$JAVA_HOME/bin:$PATH"
export JAVA_TOOL_OPTIONS="-XX:ActiveProcessorCount=8"
taskset -c 0-7 make -C "$NOOP_HOME" -j8 sim-verilog IN_XSDEV_DOCKER=y \
  CONFIG=DefaultConfig NUM_CORES=1 LLC=OpenLLC ISSUE=E.b DISABLE_PERF=1 \
  WITH_CHISELDB=0 WITH_CONSTANTIN=0 JVM_XMX=82G
ulimit -s 65536
python3 scripts/benchmark.py
python3 scripts/report.py
```

The [runner](scripts/benchmark.py) validates both tracks, then measures three clean builds per simulator and track. Each timed simulation uses the executable from its own build. All builds and runs use CPUs 0–7. Each batch launches one process per CPU. Each iterative run launches one eight-thread process. The two engines alternate who goes first across repetitions. The runner checks the source pins, workload and reference hashes and compares every process with the corresponding Verilator validation.

Find the input manifest, commands, logs, raw UART bytes, executables and measurements in `.work/round/`. Use `--output PATH` for a fresh round on a different volume, then `python3 scripts/report.py PATH` to check the results or add `--csv` to list the samples. The runner refuses to overwrite a sample.

To run in stages instead, use `python3 scripts/benchmark.py --sample validation` once. After validation, run the three build-and-run repetitions with the same output path:

```sh
for sample in 1 2 3; do
  python3 scripts/benchmark.py --sample "$sample" || exit 1
done
```

## Contributing

We accept [simulator submissions](CONTRIBUTING.md#submit-a-simulator) **only through pull requests, one simulator per PR**. You can enter either track or both. Include the public source submodule, a `how-to.md` guide, and any adapters or scripts under `simulators/<id>/`. The entire toolchain must be open source. Anyone must be able to build and run the simulator locally without a container or VM image.

You're welcome to include local performance numbers in the PR for reference. **Only measurements made and published by the maintainers count toward the rankings.** If you have a question about a published result, please [open an issue](https://github.com/Wolf-Tungsten/open-rtl-sim-bench/issues/new).

## License

The [MIT License](LICENSE) covers the documentation, scripts, and other original contributions in this repository. XiangShan, Verilator, and all other submodules retain their upstream licenses.
