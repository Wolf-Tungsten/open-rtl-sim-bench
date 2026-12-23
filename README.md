# Open RTL Sim Bench

Large language models are becoming part of the chip design workflow, helping engineers write RTL and generate tests faster. For complex designs, RTL simulation is already a major bottleneck. The time it takes to verify a change often sets the pace of the entire design cycle.

We expect the demand for faster feedback to drive a surge in new RTL simulators. We built **Open RTL Sim Bench** to help engineers find open-source simulators that combine speed and reliability on real-world designs.

We require every simulator to **run XiangShan with Difftest enabled**. This means simulating a complex, out-of-order RISC-V processor while Difftest checks its architectural state against the NEMU reference model. We believe simulators that clear this bar can meet the demands of industrial RTL verification.

To qualify, a simulator must run XiangShan's two-iteration CoreMark image from reset to a good trap and match Verilator's guest results exactly. We rank qualifying simulators by **simulated cycles per wall-clock second**.

[Benchmark rules](RULES.md) · [Submit a simulator](CONTRIBUTING.md) · [Source pins](.gitmodules)

## Leaderboard

**No verified results yet.** Verilator is the reference for the first round. Its speedup is 1.00× by definition. Measured throughput and rankings will appear here after a reproducible run.

| Rank | Simulator at commit | Median cycles/s | Range | Speedup vs Verilator | Evidence |
| ---: | --- | ---: | ---: | ---: | --- |

The first round uses one XiangShan core and one host CPU thread. The CoreMark score printed by the guest is a correctness check. A faster simulator produces the same guest output in less wall-clock time.

## Get the sources

```sh
git clone https://github.com/Wolf-Tungsten/open-rtl-sim-bench.git
cd open-rtl-sim-bench
git submodule update --init designs/xiangshan simulators/verilator
export NOOP_HOME="$PWD/designs/xiangshan"
make -C "$NOOP_HOME" init
```

The final command initializes the dependencies selected by XiangShan, including Difftest and the ready-to-run images. These steps prepare the source tree without building a simulator or starting a benchmark.

| Component | Pinned source | Role |
| --- | --- | --- |
| XiangShan Kunminghu V3 | [`111107722f`](https://github.com/OpenXiangShan/XiangShan/tree/111107722fb71aede19ef2195212f5605a296b2f) | Single-core `DefaultConfig` design |
| Difftest | [`ffc83021e3`](https://github.com/OpenXiangShan/difftest/tree/ffc83021e3b3ea18139b93717468c96689ff1ff2) | Checks architectural execution against NEMU |
| ready-to-run | [`86874aec87`](https://github.com/OpenXiangShan/ready-to-run/tree/86874aec87c2528a17bb45de431bed7d4e9ab9ce) | CoreMark binary and NEMU reference library |
| Verilator 5.046 | [`24b2ac24c7`](https://github.com/verilator/verilator/tree/24b2ac24c721fdad89bba75a492e02c6aa63f32e) | Reference RTL simulator |

## Project plan

1. **Define the comparison.** Pin the sources, publish the rules, and invite community review.
2. **Establish the baseline.** Publish a repeatable build and timing procedure, a complete Verilator log, and the expected guest results.
3. **Open the first round.** Review simulator integrations, reproduce eligible runs on the same host, and publish the measurements and logs.

Simulator proposals are welcome before the first round. See how to [propose a simulator](CONTRIBUTING.md#propose-a-simulator) or [submit a result](CONTRIBUTING.md#submit-a-result).

## License

The [MIT License](LICENSE) covers the documentation, scripts, and other original contributions in this repository. XiangShan, Verilator, and all other submodules retain their upstream licenses.
