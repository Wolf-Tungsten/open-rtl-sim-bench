# Open RTL Simulator Benchmark

Large language models are becoming part of the chip design workflow, helping engineers write RTL and generate tests faster. For complex designs, RTL simulation is already a major bottleneck. The time it takes to verify a change often sets the pace of the entire design cycle.

We expect the demand for faster feedback to drive a surge in new RTL simulators. We built **Open RTL Simulator Benchmark** to help engineers find open-source simulators that combine speed and reliability on real-world designs.

We require every simulator to **run XiangShan with Difftest enabled**. This means simulating a complex, out-of-order RISC-V processor while Difftest checks its architectural state against the NEMU reference model. We believe simulators that clear this bar can meet the demands of industrial RTL verification.

Each CoreMark run must **pass Difftest** and match Verilator's **final UART output** and **simulated cycle count**. Engines can use different random number generators and seeds. Simulators without a seed option are welcome. We pin each simulator as a Git submodule and require the entire toolchain, including any C++ compiler, to be open source.

[Benchmark rules](RULES.md) · [Submit a simulator](CONTRIBUTING.md#submit-a-simulator) · [Question a published result](CONTRIBUTING.md#question-a-published-result) · [Source pins](.gitmodules)

## Leaderboards

**No verified results yet.** Project maintainers measure every entry on the same host and publish only passing results for each track. If a run doesn't pass, we'll [share feedback](CONTRIBUTING.md#review-and-feedback) on the exact commit we tested in your pull request. We're happy to rerun the track after a fix.

Both tracks use the same two-iteration CoreMark image and the same eight logical CPUs. Each process simulates one XiangShan core with its own Difftest reference.

### Batch regression · 8 processes × 1 thread

**How much work can a regression server finish in a given time?** Verification teams run independent simulations in parallel against a shared build. To measure that throughput with a fixed workload, we launch eight single-threaded processes together. Each runs a fresh copy of the same CoreMark image. We divide their combined guest cycles by the time from the first launch to the last exit.

| Rank | Simulator at commit | Aggregate cycles/s ↑ | Speedup | Batch time (s) ↓ | RTL compile (s) ↓ | Compile speedup | Evidence |
| ---: | --- | ---: | ---: | ---: | ---: | ---: | --- |

### Iterative development · 1 process × 8 threads

**How long does an engineer wait for feedback after an RTL edit?** The next edit often depends on the outcome of one test. Here, eight simulation threads work together in a single process to finish one CoreMark run. We measure the time to build the updated design and the time to run it separately.

| Rank | Simulator at commit | Cycles/s ↑ | Speedup | Run time (s) ↓ | RTL compile (s) ↓ | Compile speedup | Evidence |
| ---: | --- | ---: | ---: | ---: | ---: | ---: | --- |

We rank simulators by median cycles per wall-clock second in each track. We report times and rates as medians with ranges over three samples. Both speedups use Verilator in the same track and round as the baseline.

Each track reports the time to turn RTL into a runnable simulation binary using up to eight logical CPUs. An interpreter with no separate compilation step receives `N/A`. See the [timing rules](RULES.md#4-measure-and-rank).

## Keeping results comparable

We track [XiangShan mainline](https://github.com/OpenXiangShan/XiangShan), currently `kunminghu-v3`, and select the [latest stable Verilator release](https://github.com/verilator/verilator/tree/stable) at the start of each round. We periodically refresh the workload and look for faster CPUs. Each round pins exact source revisions. When the design, workload, Verilator release, or platform changes, we rebuild and retest **every entry** in each track it supports on the same machine under the same conditions.

Each commit on `main` includes results from only the latest published round. Browse the [history of `main`](https://github.com/Wolf-Tungsten/open-rtl-sim-bench/commits/main/) to see earlier leaderboards and their supporting data.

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
| Verilator 5.054 | [`bbb60a4039`](https://github.com/verilator/verilator/tree/bbb60a403932a9f695cb6ff001ceb73de6ad9234) | [Reference simulator and local build guide](simulators/verilator/how-to.md) |

## Project plan

1. **Define the comparison.** Pin the sources, publish the rules, and invite community review.
2. **Establish the baselines.** Publish the host and CPU allocation, reproducible build instructions, and passing Verilator logs with the reference UART output and cycle count for both tracks.
3. **Open the first round.** Review simulator integrations, benchmark eligible entries on the same host, and publish the measurements and logs.

## Contributing

We accept [simulator submissions](CONTRIBUTING.md#submit-a-simulator) **only through pull requests, one simulator per PR**. You can enter either track or both. Include the public source submodule, a `how-to.md` guide, and any adapters or scripts under `simulators/<id>/`. The entire toolchain must be open source. Anyone must be able to build and run the simulator locally without a container or VM image.

You're welcome to include local performance numbers in the PR for reference. **Only measurements made and published by the maintainers count toward the rankings.** If you have a question about a published result, please [open an issue](https://github.com/Wolf-Tungsten/open-rtl-sim-bench/issues/new).

## License

The [MIT License](LICENSE) covers the documentation, scripts, and other original contributions in this repository. XiangShan, Verilator, and all other submodules retain their upstream licenses.
