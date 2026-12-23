# GRHSIM 0.3.1 · round 1

[GRHSIM `0697898429`](https://github.com/Wolf-Tungsten/grhsim/tree/0697898429dbb7b838cf9f8dfb1f8e2192772096) · [Difftest host `70d5c6fbd6`](https://github.com/OpenXiangShan/difftest/tree/70d5c6fbd6cc00c8405a800ffb62bef3616b84f7) · [Build and run](../../simulators/grhsim/how-to.md) · [Host, inputs and logs](../README.md) · [All samples and executable hashes](../samples.csv)

The GRHSIM host supports both single-threaded and eight-threaded simulation. It consumes the FIRRTL and generated DPI interface from the same XiangShan elaboration as Verilator. GRHSIM reports two-state handling of undefined read-under-write behavior and Verilog conversion and port warnings. See the build logs for details.

Both validations and all six timed samples passed. Each of the 36 processes exited with status 0, passed NEMU Difftest and matched the [reference UART](../README.md#correctness) and 294,977 guest cycles. Validation durations are recorded for diagnostics only. The summary uses the three numbered samples; parentheses give the minimum and maximum.

## Batch regression

Eight single-threaded processes on CPUs 0–7. The rate uses 2,359,816 aggregate guest cycles per batch.

| Sample | RTL compile (s) | Batch time (s) | Aggregate cycles/s | Passing processes |
| --- | ---: | ---: | ---: | ---: |
| Validation | 374.677 | 66.066 | 35,719.32 | 8/8 |
| 1 | 363.318 | 65.882 | 35,818.83 | 8/8 |
| 2 | 362.079 | 66.087 | 35,707.45 | 8/8 |
| 3 | 362.168 | 65.859 | 35,831.26 | 8/8 |
| Median (range) | 362.168 (362.079–363.318) | 65.882 (65.859–66.087) | 35,819 (35,707–35,831) | — |

Relative to Verilator: **6.47×** simulation throughput, **1.34×** compile speedup.

## Iterative development

One eight-threaded process on CPUs 0–7. The rate uses 294,977 guest cycles per run.

| Sample | RTL compile (s) | Run time (s) | Cycles/s | Passing processes |
| --- | ---: | ---: | ---: | ---: |
| Validation | 402.606 | 13.082 | 22,548.01 | 1/1 |
| 1 | 400.042 | 13.004 | 22,683.40 | 1/1 |
| 2 | 401.878 | 12.954 | 22,770.65 | 1/1 |
| 3 | 402.350 | 13.032 | 22,635.58 | 1/1 |
| Median (range) | 401.878 (400.042–402.350) | 13.004 (12.954–13.032) | 22,683 (22,636–22,771) | — |

Relative to Verilator: **7.24×** simulation throughput, **1.29×** compile speedup.
