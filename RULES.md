# Benchmark rules

**Draft v1 · XiangShan CoreMark · Single host thread**

These rules define the first comparison. The first measured round starts only after the maintainers publish a complete Verilator reference run, its build recipe, the host configuration, and the guest results to match. A proposal can be reviewed before then.

## 1. Who can enter

- Each simulator, including Verilator, must be available from a public Git repository under an [OSI-approved open-source license](https://opensource.org/licenses). Provide the license file and a build procedure that works from source. A public binary or a research paper alone is insufficient.
- Add the simulator as a Git submodule under `simulators/<id>`. Commit both the public HTTPS URL in `.gitmodules` and the submodule pointer to an exact upstream commit. Any required fork, patch, plugin, or adapter must also be open source and reproducible. The measured simulation path must be available without a proprietary simulator or private service.
- The simulator must execute the complete XiangShan simulation top with Difftest enabled. Compiling the design, booting it, or completing a fixed number of cycles is insufficient for a ranking.

## 2. What stays fixed

The [source pins](README.md#get-the-sources) in the benchmark commit define the round. Use the Difftest and ready-to-run revisions pinned inside XiangShan. Keep the Verilator baseline and all candidates on the same profile.

| Setting | First round |
| --- | --- |
| Design | Kunminghu V3, `SimTop`, `CONFIG=DefaultConfig`, `NUM_CORES=1` |
| Cache and memory | `LLC=OpenLLC`, `ISSUE=E.b`, default simulated memory, no external memory backend |
| Instrumentation | Difftest and design assertions enabled. Performance debug instrumentation disabled with `DISABLE_PERF=1`. ChiselDB, ConstantIn, tracing, coverage, and snapshots off |
| Workload | `ready-to-run/coremark-2-iteration.bin`, run from reset through completion |
| Reference model | `ready-to-run/riscv64-nemu-interpreter-so`, passed explicitly with `--diff` |
| Runtime | Seed 1, default reset sequence, one simulation thread, one logical CPU for the full process tree |

Paths in the input table are relative to `designs/xiangshan/`. Check the two inputs before collecting results.

| Input | SHA-256 |
| --- | --- |
| `ready-to-run/coremark-2-iteration.bin` | `c764afb8bfd69542620a4794b858867dd1e455efaac56c28eb477f1732f83e8e` |
| `ready-to-run/riscv64-nemu-interpreter-so` | `dda75984fa4ad0116b9e8bc7f012c7fe98ec1383449f91f2f3e15f71de2967ff` |

A simulator may consume SystemVerilog or FIRRTL generated from the same pinned design and configuration. Document the generation commands and any interface changes needed to connect Difftest. Changes may adapt the interface while preserving the DUT, clock and reset behavior, memory timing, and all checks.

General optimizations that preserve RTL behavior are welcome. Disclose all flags. The first round excludes profile-guided optimization, workload-specific shortcuts, instruction or trace replay, precomputed results, and offloading work to another CPU or accelerator. Build parallelism is unrestricted.

## 3. Pass the correctness gate

Set `NOOP_HOME` to the absolute path of the XiangShan checkout and `EMU` to the emulator executable. Use the following arguments with the standard XiangShan emulator. An adapter must provide equivalent behavior and record the actual command.

```sh
"$EMU" -s 1 \
  -i "$NOOP_HOME/ready-to-run/coremark-2-iteration.bin" \
  --diff "$NOOP_HOME/ready-to-run/riscv64-nemu-interpreter-so"
```

Apply these checks to **every** run, including Verilator and warm-ups.

1. Verify the image and reference library. The log must identify the NEMU reference and report `Difftest enabled.` when the first instruction commits. Keep differential checking active through termination. Never use `--no-diff`, `--no-link`, or a skipped checking interval.
2. Require a normal exit with status zero, a complete two-iteration CoreMark report, and exactly one `HIT GOOD TRAP` for core 0. Reject mismatches, assertion failures, bad traps, timeouts, cycle or instruction limits, and incomplete logs even when the process exits successfully.
3. Compare the following fields with the same round's Verilator reference. Every field is required and must match exactly after removing terminal colors and normalizing whitespace, thousands separators, and hexadecimal case.

| Evidence | Fields that must agree |
| --- | --- |
| CoreMark parameters | Run type, size, iteration count, guest compiler version |
| CoreMark checksums | `seedcrc`, `crclist`, `crcmatrix`, `crcstate`, `crcfinal` |
| Guest output | Reported total time, completion time, and CoreMark iterations per second |
| Difftest and emulator | Good-trap PC, `instrCnt`, `cycleCnt`, seed, and `Guest cycle spent` |

Compare each counter with its own reference value. The emulator's `Guest cycle spent` and the core's `cycleCnt` can differ. Ignore host time, build timestamps, local paths, and simulator-specific banners when checking guest equality.

If Verilator produces inconsistent guest results, pause the round and resolve the cause. If a candidate fails, retain its diagnostics and exclude it until a corrected submission passes the complete procedure.

## 4. Measure and rank

1. Use one designated host for a round. Fix the OS, CPU affinity, CPU frequency policy, host compiler version, and memory settings. Reserve the physical core, keep its SMT sibling idle, and run one simulator at a time. Pin the checker and any helper processes to the same logical CPU.
2. Build each simulator and model before timing. Run one complete untimed validation per entry, starting with Verilator. Then collect **three** timed runs per entry in fresh processes. Interleave the entries in three passes, rotating the starting entry each pass. Publish the order and all samples.
3. Use an external monotonic clock from process launch through exit. Include startup, reset, Difftest, guest execution, and shutdown. Exclude source generation, model compilation, and subsequent log analysis. Record build time and peak memory separately if available.
4. For each passing run, divide `Guest cycle spent` by elapsed wall-clock seconds. Rank by the median of the three rates, highest first. Divide each median by Verilator's median in the same round to get speedup. Use unrounded rates for ranking, share equal ranks for exact ties, and show the sample range alongside the median.

Never select the fastest sample or drop a slow run. Document external interruptions and rerun the affected comparison in full. Keep the original evidence. A change to the design, workload, checker, reference simulator, hardware, or measurement protocol starts a new round. Keep earlier results tied to their original conditions.

## 5. Publish evidence

Follow the [submission checklist](CONTRIBUTING.md#submit-a-result). Maintainers review the source and reproduce the comparison on the designated host before publishing a ranked entry. Results from other hardware may be shared as community reports and remain outside the official ranking.

A ranking applies only to this workload, configuration, and host. It makes no claim about general simulator compliance or an official CoreMark processor score.
