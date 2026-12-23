# XiangShan CoreMark · round 1

Local measurements, 2026-12-23 UTC. [Verilator 5.054](verilator/README.md) is the reference. [GRHSIM 0.3.1](grhsim/README.md) enters both tracks. See the [leaderboards](../README.md#leaderboards) for the comparison and [samples.csv](samples.csv) for the original order, timestamps, nanosecond durations and executable hashes.

## Host

| Item | Setting |
| --- | --- |
| CPU | AMD Ryzen 9 7950X3D, microcode `0xa60120c`, one socket |
| Allocation | Linux CPUs 0–7, eight physical cores on NUMA node 0 sharing a 96 MiB L3 |
| SMT | On elsewhere; siblings 16–23 offline. Online CPUs: 0–15, 24–31 |
| Frequency | `amd-pstate-epp`, `powersave`, `balance_performance`, boost enabled. Limits 2,985,835–5,763,356 kHz, not a locked clock |
| OS | Ubuntu 24.04.4 LTS x86-64, Linux `7.0.0-28-generic` |
| Memory | 187 GiB RAM, 8 GiB swap. Shared RTL and per-sample builds on an executable tmpfs |
| Execution | Native Linux, 64 MiB stack limit, no container, no simultaneous benchmark runs |

## Sources and inputs

The checkout is based on `db6cad60e74f351d0792238ec5203059154279d3` plus this integration. See [source pins](../README.md#get-the-sources), [toolchain and licenses](../TOOLCHAIN.md) and [build commands](../README.md#reproduce-the-round). The archive includes the recursive Git submodule status in `setup/submodules.txt`. A leading minus indicates a nested dependency not requested by XiangShan's `make init`. All initialized checkouts match their pins.

Both simulators use one elaboration of Kunminghu V3 `DefaultConfig` with Difftest and assertions enabled. Verilator consumes split SystemVerilog, GRHSIM the FIRRTL from that same elaboration. XiangShan's Difftest `ffc83021e3` supplies the shared generated DPI interface and Verilator host. The [GRHSIM host](../simulators/grhsim/how-to.md#select-difftest) uses `70d5c6fbd6` for both thread configurations. The [UART patch](../scripts/uart.patch) changes only the output destination and write-error handling in temporary copies of the emulator.

| Input | SHA-256 |
| --- | --- |
| CoreMark two-iteration image | `c764afb8bfd69542620a4794b858867dd1e455efaac56c28eb477f1732f83e8e` |
| NEMU reference library | `dda75984fa4ad0116b9e8bc7f012c7fe98ec1383449f91f2f3e15f71de2967ff` |
| `rtl/SimTop.fir` | `bdcaeaf41883142962d37f661b9c23be3d21dd99f4516b7a33cdf22c69f4045f` |
| `rtl/SimTop.sv` | `e545861b0b9fb0f8c5c6b5df137c490718dbe9e4c8790519b9acb5782a35ad96` |
| `inputs.sha256`, all 2,192 RTL and generated interface files | `433f82faf9798b0c1757e246e312cac6986044e83d41c96c8474bfcee0ae39c8` |

## Measurement

Each validation and timed sample starts from an empty build directory. The [runner](../scripts/benchmark.py) limits itself and its children to CPUs 0–7. It uses `make -j8`, `CCACHE_DISABLE=1`, no PGO, and no object reuse. Simulator installation and shared elaboration are excluded. The compile timer spans the Difftest `emu` build, from invoking Make through translation, C++ compilation and linking. Each sample runs its own executable with `-s 1`, the pinned image, and explicit `--diff` reference.

Both timers use `time.monotonic_ns()`. The simulation timer starts before the first process launch and ends after the last exit. Batch processes start on individual CPUs 0 through 7. The iterative process starts on CPUs 0–7 with `--threads 8 --threads-dpi all`. Verilator's automatic NUMA placement is disabled with `VERILATOR_NUMA_STRATEGY=none`. One second after launch the runner checks thread counts, pins threads in ascending thread-ID order to the assigned CPUs and reads back the masks. This step is inside the simulation timer.

| Phase | Batch, in order | Iterative, in order |
| --- | --- | --- |
| Validation, excluded | Verilator → GRHSIM | Verilator → GRHSIM |
| Sample 1 | Verilator → GRHSIM | Verilator → GRHSIM |
| Sample 2 | GRHSIM → Verilator | GRHSIM → Verilator |
| Sample 3 | Verilator → GRHSIM | Verilator → GRHSIM |

Each row runs batch first, then iterative. Two preliminary starts were interrupted before completing a sample as the build policy was being decided: a partial Verilator build and a run reusing a validation executable. Neither produced a measurement. The three complete repetitions all use the clean-build procedure. No completed sample was discarded.

## Correctness

All 72 processes (18 validation, 54 timed) exited successfully with NEMU Difftest enabled, one `HIT GOOD TRAP` and no mismatch. Every process matched its track's Verilator validation: **294,977 guest cycles** and **419 identical UART bytes**. The throughput numerator is 2,359,816 guest cycles per batch and 294,977 per iterative run. The separate core `cycleCnt` of 294,971 is not the guest counter.

UART SHA-256: `1e06872f64631c83f11cd3009a10d987e5dfd1040d14c433af25e4252ed31f6c`. The display below uses normalized line endings. The archive preserves all 14 CRLF-terminated lines for each process.

```text
Running CoreMark for 2 iterations
2K performance run parameters for coremark.
CoreMark Size    : 666
Total time (ms)  : 2235
Iterations       : 2
Compiler version : GCC13.2.0
seedcrc          : 0xe9f5
[0]crclist       : 0xe714
[0]crcmatrix     : 0x1fd7
[0]crcstate      : 0x8e3a
[0]crcfinal      : 0x72be
Finished in 2235 ms.
==================================================
CoreMark Iterations/Sec 894
```

The time printed by CoreMark is guest output, not host elapsed time. These rates describe simulation throughput on this host, not a processor's CoreMark score.

## Verify the evidence

[Download the logs and manifests](round-1-2026-12-23.tar.xz). SHA-256: `882916782f5e8db2e7d6507bc534169ada5e6cc003f013cb745948243a9b54f7`. This archive contains no generated RTL, compiled models or workload binaries. Local paths in logs use `$REPO_ROOT`, `$HOME` and `$SCRATCH`. UTC timestamps in the CSV and JSON establish run order; host-local compiler timestamps use UTC+08:00.

From the repository root, verify the archive, recheck all process logs and UART bytes, and reproduce the CSV and leaderboards without building the design:

```sh
archive=results/round-1-2026-12-23.tar.xz
echo "882916782f5e8db2e7d6507bc534169ada5e6cc003f013cb745948243a9b54f7  $archive" | sha256sum -c -
evidence=$(mktemp -d)
tar -xJf "$archive" -C "$evidence"
sha256sum -c "$evidence/setup/runner.sha256"
python3 scripts/report.py "$evidence"
python3 scripts/report.py "$evidence" --csv | cmp - results/samples.csv
```

The archive groups files by `<validation|1|2|3>/<batch|iterative>/<verilator|grhsim>/`. Each group contains `build.log`, GNU time diagnostics in `time.log`, `sample.json`, and a separate `.log` and `.uart` for each worker. The report checks executable digests too when run against the original local output containing the binaries. Use the [reproduction commands](../README.md#reproduce-the-round) for a fresh round.
