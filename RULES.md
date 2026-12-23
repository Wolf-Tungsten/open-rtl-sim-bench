# Benchmark rules

**First-round draft · XiangShan CoreMark · 8 logical CPUs**

Both tracks run the same CoreMark image on the same host. Batch regression measures how much work eight independent simulations complete together. Iterative development measures how quickly eight threads finish one simulation. The first round opens once maintainers publish the host configuration, build recipes, complete Verilator logs for both tracks, and the expected guest results.

## 1. Who can enter

- Each simulator, including Verilator, must be available from a public Git repository under an [OSI-approved open-source license](https://opensource.org/licenses). Provide the license file and a build procedure that works from source. A public binary or a research paper alone is insufficient.
- The entire build and simulation toolchain must be open source, including RTL frontends, code generators, C++ compilers, linkers, plugins, runtime libraries, Difftest, and the NEMU reference model. Publish each component's source URL, exact revision or release, and OSI-approved license. The build and run must be reproducible without proprietary tools or private services.
- Submit one directory under `simulators/<id>/` for each simulator. It must contain `upstream/` as a Git submodule pinned to an exact upstream commit and a required `how-to.md`. Optional open-source adapters, patches, and helper scripts may sit alongside them. Commit the public HTTPS URL in `.gitmodules` and provide all source needed to build and run locally.
- The simulator must execute the complete XiangShan simulation top with Difftest enabled. Compiling the design, booting it, or completing a fixed number of cycles is insufficient for a ranking.

## 2. What stays fixed

The [source pins](README.md#get-the-sources) in the benchmark commit define the round. Use the Difftest and ready-to-run revisions pinned inside XiangShan. Keep the Verilator baseline and all candidates on the same profile.

| Setting | First round |
| --- | --- |
| Design | Kunminghu V3, `SimTop`, `CONFIG=DefaultConfig`, `NUM_CORES=1` |
| Cache and memory | `LLC=OpenLLC`, `ISSUE=E.b`, default simulated memory, no external memory backend |
| Instrumentation | Difftest and design assertions enabled. Performance debug instrumentation disabled with `DISABLE_PERF=1`. ChiselDB, ConstantIn, tracing, coverage, and snapshots off |
| Workload | `ready-to-run/coremark-2-iteration.bin` with seed `1`, default reset sequence, and identical guest and checker arguments for every run |
| Reference model | `ready-to-run/riscv64-nemu-interpreter-so`, passed explicitly with `--diff` |
| Host budget | The same 8 logical CPUs for both tracks and all builds |
| Batch regression | 8 concurrent processes × 1 simulation thread, each running the same image independently |
| Iterative development | 1 process × 8 simulation threads, all advancing one instance of the same image |

Verify both inputs relative to `designs/xiangshan/` before measurement. The pinned ready-to-run history identifies the source revisions for the [CoreMark image](https://github.com/OpenXiangShan/ready-to-run/commit/ddeb5c66bb1d65ceabc3236cc56f336d674764e6) and the [NEMU library](https://github.com/OpenXiangShan/ready-to-run/commit/be3684cb94f35c5b31dc53bc2b319be97adc6074).

| Input | Upstream source | SHA-256 |
| --- | --- | --- |
| `ready-to-run/coremark-2-iteration.bin` | [nexus-am `e0acf46098`](https://github.com/OpenXiangShan/nexus-am/tree/e0acf4609821b099d8e30cc62573024c43fe9001/apps/coremark) | `c764afb8bfd69542620a4794b858867dd1e455efaac56c28eb477f1732f83e8e` |
| `ready-to-run/riscv64-nemu-interpreter-so` | [NEMU `75ef4aed42`](https://github.com/OpenXiangShan/NEMU/tree/75ef4aed42da43fe6da78e020398c072d3e4a3c5) ([MulanPSL-2.0](https://github.com/OpenXiangShan/NEMU/blob/75ef4aed42da43fe6da78e020398c072d3e4a3c5/LICENSE)) | `dda75984fa4ad0116b9e8bc7f012c7fe98ec1383449f91f2f3e15f71de2967ff` |

A simulator may consume SystemVerilog or FIRRTL generated from the same pinned design and configuration. Document the generation commands and any interface changes needed to connect Difftest. Preserve the DUT, clock and reset behavior, memory timing, and all checks. A simulator qualifies for each track independently and must support that track's process and thread configuration.

General optimizations that preserve RTL behavior are welcome. Disclose all flags. The first round excludes profile-guided optimization, workload-specific shortcuts, instruction or trace replay, precomputed results, and offloading work outside the assigned CPUs.

## 3. Pass the correctness gate

Set `NOOP_HOME` to the absolute path of the XiangShan checkout and `EMU` to the emulator executable. Use the pinned image and arguments shown here for every run. An adapter must provide equivalent behavior and record the actual command.

```sh
"$EMU" -s 1 \
  -i "$NOOP_HOME/ready-to-run/coremark-2-iteration.bin" \
  --diff "$NOOP_HOME/ready-to-run/riscv64-nemu-interpreter-so"
```

Apply these checks to **every** run, including Verilator and warm-ups.

1. Verify the image and reference library. The log must identify the pinned NEMU reference and report `Difftest enabled.` when the first instruction commits. Keep differential checking active through termination. Never use `--no-diff`, `--no-link`, or a skipped checking interval.
2. Require a normal exit with status zero, exactly one `HIT GOOD TRAP` for core 0, and the complete CoreMark output. Reject mismatches, assertion failures, bad traps, timeouts, cycle or instruction limits, and incomplete logs even when the process exits successfully.
3. Compare each run with the Verilator reference for this CoreMark workload. Match guest output, checksums, trap information, `instrCnt`, `cycleCnt`, and `Guest cycle spent` exactly after removing terminal colors and normalizing whitespace, thousands separators, and hexadecimal case. The following fields are required.

| CoreMark evidence | Fields that must agree |
| --- | --- |
| CoreMark parameters | Run type, size, iteration count, guest compiler version |
| CoreMark checksums | `seedcrc`, `crclist`, `crcmatrix`, `crcstate`, `crcfinal` |
| Guest output | Reported total time, completion time, and CoreMark iterations per second |
| Difftest and emulator | Good-trap PC, `instrCnt`, `cycleCnt`, seed, and `Guest cycle spent` |

Compare each counter with its own reference value. The emulator's `Guest cycle spent` and the core's `cycleCnt` can differ. Ignore host time, build timestamps, local paths, and simulator-specific banners when checking guest equality.

All rows apply to this round's CoreMark workload. Require every process to exit successfully and reach a good trap.

If Verilator produces inconsistent guest results, pause the round and resolve the cause. If a candidate fails, retain its diagnostics and exclude it until a corrected submission passes the complete procedure.

## 4. Measure and rank

### Shared host conditions

Use one designated host for every simulator and both tracks in a round. Use the fastest CPU platform maintainers can provide, and record CPU model and microcode, OS and kernel, memory, SMT state, and CPU frequency and power policy. Keep the host and allocation unchanged for every entry. Prefer eight physical cores with their SMT siblings idle. If unavailable, disclose the topology and use the same eight logical CPUs for every entry. Pin every process and child process to the assigned CPUs. Publish affinity and frequency settings. No unrelated benchmark workload may run during measurement.

### RTL compilation time

Measure compilation independently for each track. Start with the identical, published XiangShan RTL input and configuration for every simulator. Record artifact hashes. Include simulator-specific frontend conversion or translation, model generation, C++ compilation, and linking. Time from the first simulator-specific processing until the runnable simulation executable is ready. Use the track's thread configuration. Allow up to eight CPUs for each complete build. Exclude common XiangShan design elaboration, simulator installation, dependency downloads, and unrelated setup.

If a simulator directly interprets its input and has no separate executable-generation phase, report `N/A (interpreted)`, describe the loading path, and report any separately measurable load time. For JIT or incremental compilation, disclose when work occurs, report the relevant compile and runtime times separately where possible, and state any limitations in comparison. Never hide JIT compilation inside an `N/A` entry.

Collect three timed builds per entry and track from equivalent clean build states. Disable caches such as ccache or clear them before each sample. Include commands, input hashes, tool versions, thread limits, and all samples. Report median and range. Compile speedup is Verilator's median build time divided by the candidate's median build time. If compilation is `N/A`, its speedup is also `N/A`. Keep build and simulation measurements separate.

### Batch regression track

This track models running many independent regression jobs in parallel. Each batch launches eight independent single-threaded processes on eight assigned logical CPUs. Every process runs the same image, seed, and arguments from reset with Difftest enabled. Each process must pass correctness independently. Start the external timer immediately before launching the first process. Stop it after the last process exits. Sum the eight `Guest cycle spent` counts and divide by the whole-batch wall time to obtain **aggregate cycles per second**. Do not add individual process wall times. Collect three fresh batches per entry.

### Iterative development track

This track models an engineer waiting for one focused simulation result after changing RTL. Run one simulator process with eight simulation threads on the same CoreMark image, seed, and arguments as the batch track. The eight threads cooperate within the process to advance one simulation. Time from process launch through exit. Collect three fresh runs per entry. Report wall time, `Guest cycle spent`, and cycles per second for every sample.

### Repetition and ranking

Perform an untimed correctness validation before measurement. Then collect three timed samples for every simulator in each applicable track. Run only one entry at a time, apart from the eight processes within each batch sample. Interleave the simulator order across repetitions. Publish order, all samples, and disruptions. Rerun affected samples using the same procedure for every entry.

For both tracks, rank by median cycles per second, highest first. Report median throughput and range over the three samples. Divide each candidate's unrounded median throughput by Verilator's median throughput in the same track and round for speedup. Batch throughput is aggregate cycles across all eight runs divided by batch wall time. Iterative throughput uses the single process's guest cycles divided by its wall time. Report compilation separately and never fold it into simulation speed.

Never select only the fastest sample or omit a slow run. A change to XiangShan, generated RTL, CoreMark image or arguments, checker, reference simulator, host, CPU allocation, or procedure starts a new round. Rebuild and fully retest every entry in both tracks under the new conditions. Preserve earlier rounds and evidence separately.

## 5. Publish evidence

Follow the [submission checklist](CONTRIBUTING.md#submit-a-result). Maintainers track XiangShan mainline and periodically update the design and CoreMark workload and consider stronger available hosts. Each accepted update starts a new round. Retest every eligible simulator from scratch in both tracks using the same inputs and host. Do not publish a complete new-round ranking until all entries have been retested.

Maintainers review the source, open-source license, correctness logs, compile evidence, and performance results before publishing an entry. Results from other hardware may be shared as community reports and remain outside the official ranking. A ranking applies only to its published workload set, design, configuration, toolchain, and host. It makes no claim about general simulator compliance or an official CoreMark processor score.
