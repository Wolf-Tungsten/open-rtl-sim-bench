# Verilator 5.054 · round 1

[Verilator `bbb60a4039`](https://github.com/verilator/verilator/tree/bbb60a403932a9f695cb6ff001ceb73de6ad9234) · [Difftest host `ffc83021e3`](https://github.com/OpenXiangShan/difftest/tree/ffc83021e3b3ea18139b93717468c96689ff1ff2) · [Build and run](../../simulators/verilator/how-to.md) · [Host, inputs and logs](../README.md) · [All samples and executable hashes](../samples.csv)

This is the reference for both tracks. The split SystemVerilog and Difftest interface come from a single XiangShan elaboration. Each track uses its own validation as the reference for all timed runs.

Both validations and all six timed samples passed. Each of the 36 processes exited with status 0, passed NEMU Difftest and matched the [reference UART](../README.md#correctness) and 294,977 guest cycles. Validation durations are recorded for diagnostics only. The summary uses the three numbered samples; parentheses give the minimum and maximum.

## Batch regression

Eight single-threaded processes on CPUs 0–7. The rate uses 2,359,816 aggregate guest cycles per batch.

| Sample | RTL compile (s) | Batch time (s) | Aggregate cycles/s | Passing processes |
| --- | ---: | ---: | ---: | ---: |
| Validation | 484.526 | 426.326 | 5,535.23 | 8/8 |
| 1 | 483.984 | 424.123 | 5,564.00 | 8/8 |
| 2 | 483.615 | 426.276 | 5,535.89 | 8/8 |
| 3 | 482.865 | 425.946 | 5,540.17 | 8/8 |
| Median (range) | 483.615 (482.865–483.984) | 425.946 (424.123–426.276) | 5,540 (5,536–5,564) | — |

Relative to Verilator: **1.00×** simulation throughput, **1.00×** compile speedup.

## Iterative development

One eight-threaded process on CPUs 0–7. The rate uses 294,977 guest cycles per run.

| Sample | RTL compile (s) | Run time (s) | Cycles/s | Passing processes |
| --- | ---: | ---: | ---: | ---: |
| Validation | 533.733 | 94.729 | 3,113.90 | 1/1 |
| 1 | 519.625 | 94.490 | 3,121.79 | 1/1 |
| 2 | 519.103 | 94.157 | 3,132.82 | 1/1 |
| 3 | 534.445 | 93.709 | 3,147.80 | 1/1 |
| Median (range) | 519.625 (519.103–534.445) | 94.157 (93.709–94.490) | 3,133 (3,122–3,148) | — |

Relative to Verilator: **1.00×** simulation throughput, **1.00×** compile speedup.
