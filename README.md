# Open RTL Sim Bench

Large language models are becoming part of the chip design workflow, helping engineers write RTL and generate tests faster. For complex designs, RTL simulation is already a major bottleneck. The time it takes to verify a change often sets the pace of the entire design cycle.

We expect the demand for faster feedback to drive a surge in new RTL simulators. We built **Open RTL Sim Bench** to help engineers find open-source simulators that combine speed and reliability on real-world designs.

We require every simulator to **run XiangShan with Difftest enabled**. This means simulating a complex, out-of-order RISC-V processor while Difftest checks its architectural state against the NEMU reference model. We believe simulators that clear this bar can meet the demands of industrial RTL verification.

To qualify, a simulator must run XiangShan's two-iteration CoreMark image from reset to a good trap and match Verilator's guest results exactly. We pin each simulator as a Git submodule. The simulator and its entire toolchain, including any C++ compiler, must be open source.

[Benchmark rules](RULES.md) · [Submit a simulator](CONTRIBUTING.md) · [Source pins](.gitmodules)

## Leaderboards

**No verified results yet.** Both tracks use the same CoreMark image, seed (`1`), and runtime arguments on the same eight logical CPUs. Each process simulates one XiangShan core with its own Difftest reference. The tracks differ in how they use those CPUs. Entries will show the median and full range across three timed samples.

### Batch regression · 8 processes × 1 thread

**How much work can a regression server finish in a given time?** Verification teams run independent simulations in parallel against a shared build. To measure that throughput with a fixed workload, we launch eight single-threaded processes together. Each runs a fresh copy of the same CoreMark image. We divide their combined guest cycles by the time from the first launch to the last exit.

| Rank | Simulator at commit | Total cycles/s, median (range) ↑ | Speedup | Batch time, median (range) (s) ↓ | RTL compile, median (range) (s) ↓ | Compile speedup | Evidence |
| ---: | --- | ---: | ---: | ---: | ---: | ---: | --- |

### Iterative development · 1 process × 8 threads

**How long does an engineer wait for feedback after an RTL edit?** The next edit often depends on the outcome of one test. Here, eight simulation threads work together in a single process to finish one CoreMark run. We measure the time to build the updated design and the time to run it separately.

| Rank | Simulator at commit | Cycles/s, median (range) ↑ | Speedup | Run time, median (range) (s) ↓ | RTL compile, median (range) (s) ↓ | Compile speedup | Evidence |
| ---: | --- | ---: | ---: | ---: | ---: | ---: | --- |

We rank simulators by median cycles per wall-clock second in each track. The guest's CoreMark score is a correctness check. We report times and rates as medians with ranges over three samples. Both speedups use Verilator in the same track and round as the baseline.

Each track reports the time to turn RTL into a runnable simulation binary using up to eight logical CPUs. An interpreter with no separate compilation step receives `N/A`. See the [timing rules](RULES.md#4-measure-and-rank).

## Keeping results comparable

We track [XiangShan mainline](https://github.com/OpenXiangShan/XiangShan), currently `kunminghu-v3`, and periodically update the workload and seek faster CPUs for testing. Each round pins an exact revision. Whenever the design, workload, or platform changes, we rebuild and retest **every entry in both tracks**, including Verilator, on the same machine under the same conditions. We keep earlier rounds separate.

## Get the sources

```sh
git clone https://github.com/Wolf-Tungsten/open-rtl-sim-bench.git
cd open-rtl-sim-bench
git submodule update --init designs/xiangshan simulators/verilator/upstream
export NOOP_HOME="$PWD/designs/xiangshan"
make -C "$NOOP_HOME" init
```

The final command initializes the dependencies selected by the pinned XiangShan revision, including Difftest and the ready-to-run images. These steps prepare the source tree without building a simulator or starting a benchmark.

| Component | Pinned source | Role |
| --- | --- | --- |
| XiangShan `kunminghu-v3` | [`111107722f`](https://github.com/OpenXiangShan/XiangShan/tree/111107722fb71aede19ef2195212f5605a296b2f) | Pinned first-round Kunminghu V3 `DefaultConfig` design |
| Difftest | [`ffc83021e3`](https://github.com/OpenXiangShan/difftest/tree/ffc83021e3b3ea18139b93717468c96689ff1ff2) | Checks architectural execution against NEMU |
| ready-to-run | [`86874aec87`](https://github.com/OpenXiangShan/ready-to-run/tree/86874aec87c2528a17bb45de431bed7d4e9ab9ce) | CoreMark binary and NEMU reference library |
| Verilator 5.046 | [`24b2ac24c7`](https://github.com/verilator/verilator/tree/24b2ac24c721fdad89bba75a492e02c6aa63f32e) | Reference RTL simulator |

## Project plan

1. **Define the comparison.** Pin the sources, publish the rules, and invite community review.
2. **Establish the baselines.** Publish the host and CPU allocation, reproducible build instructions, and complete Verilator logs and guest results for both tracks.
3. **Open the first round.** Review simulator integrations, reproduce eligible runs on the same host, and publish the measurements and logs.

Simulator proposals are welcome before the first round. See how to [propose a simulator](CONTRIBUTING.md#propose-a-simulator) or [submit a result](CONTRIBUTING.md#submit-a-result).

Submit each simulator as a directory under `simulators/<id>/`. Include its upstream source as a Git submodule and a required `how-to.md` with the tracks, local build steps, and run commands. Optional adapter code and helper scripts belong in the same directory. Container or virtual-machine images do not qualify as submissions. The simulator must build from source and run directly on the benchmark host. See the [submission layout and checklist](CONTRIBUTING.md#propose-a-simulator).

## License

The [MIT License](LICENSE) covers the documentation, scripts, and other original contributions in this repository. XiangShan, Verilator, and all other submodules retain their upstream licenses.
