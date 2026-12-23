# Benchmark rules

**First round · XiangShan CoreMark · 8 logical CPUs**

Both tracks run the same CoreMark image on the same host. Batch regression measures how much work eight independent simulations complete together. Iterative development measures how quickly eight threads finish one simulation. See the [first-round evidence](results/README.md) for the host, build recipes and Verilator correctness references.

## 1. Who can enter

- Each simulator, including Verilator, must be available from a public Git repository under an [OSI-approved open-source license](https://opensource.org/licenses). Provide the license file and a build procedure that works from source. A public binary or a research paper alone is insufficient.
- The entire build and simulation toolchain must be open source, including RTL frontends, code generators, C++ compilers, linkers, plugins, runtime libraries, Difftest, and the NEMU reference model. Publish each component's source URL, exact revision or release, and OSI-approved license. The build and run must be reproducible without proprietary tools or private services.
- Submit simulators [by pull request only](CONTRIBUTING.md#submit-a-simulator), one simulator per PR. A single PR can enter either track or both. Put the integration in `simulators/<id>/` with a required `how-to.md` and an `upstream/` Git submodule pinned to an exact commit. Optional open-source adapters, patches, and helper scripts may sit alongside them. Commit the public HTTPS URL in `.gitmodules` and provide all source needed to build and run locally.
- The simulator must execute the complete XiangShan simulation top with Difftest enabled. Compiling the design, booting it, or completing a fixed number of cycles is insufficient for a ranking.

## 2. What stays fixed

The [source pins](README.md#get-the-sources) in the benchmark commit define the round. Use XiangShan's pinned Difftest for elaboration and its pinned ready-to-run inputs for every simulator. Verilator also uses this Difftest revision for its C++ host. GRHSIM uses the separately pinned [Difftest host](simulators/grhsim/how-to.md) because the design's revision lacks its backend. Both consume the same generated DPI interface and run with all architectural checks enabled.

At the start of each round, select the latest stable Verilator release and pin the commit identified by its release tag. Use that commit throughout the round. Adopting a newer release starts a new round with a full retest.

| Setting | First round |
| --- | --- |
| Design | Kunminghu V3, `SimTop`, `CONFIG=DefaultConfig`, `NUM_CORES=1` |
| Cache and memory | `LLC=OpenLLC`, `ISSUE=E.b`, default simulated memory, no external memory backend |
| Instrumentation | Difftest and design assertions enabled. Performance debug instrumentation disabled with `DISABLE_PERF=1`. ChiselDB, ConstantIn, tracing, coverage, and snapshots off |
| Workload | `ready-to-run/coremark-2-iteration.bin` with the default reset sequence and the same guest inputs for every run |
| Reference model | `ready-to-run/riscv64-nemu-interpreter-so` with Difftest enabled throughout execution |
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

Apply **only these three checks** to every run, including untimed validation and each of the eight processes in a batch. Use the Verilator reference for the same round and track.

1. **Difftest passes.** Run CoreMark from reset to successful completion with the pinned NEMU reference. Keep Difftest enabled throughout. It must report no mismatches.
2. **Final UART output matches.** Compare the guest's complete serial output byte for byte with Verilator's. Exclude host messages, simulator banners, and diagnostics.
3. **Simulated cycle count matches.** Count cycles after reset through completion. The count must equal Verilator's `Guest cycle spent` for a single run. If an adapter uses a different counter name, document how it measures the same interval. Use this count for throughput as well.

**Seed control is optional.** Random number generation varies across engines, and some provide no seed option. We do not compare seeds, internal random sequences, or other log fields.

See the [Verilator reference commands](simulators/verilator/how-to.md). If Verilator itself fails Difftest or produces inconsistent UART output or cycle counts, pause the round until the baseline is reproducible.

## 4. Measure and rank

Project maintainers perform all official builds and runs, including the Verilator baseline, and publish the results. Contributors may include their own measurements in the simulator PR for reference. These numbers are optional and never enter the rankings or the official data in `results/`.

### Shared host conditions

Use one designated host for every simulator and both tracks in a round. Use the fastest CPU platform maintainers can provide, and record CPU model and microcode, OS and kernel, memory, SMT state, and CPU frequency and power policy. Keep the host and allocation unchanged for every entry. Prefer eight physical cores with their SMT siblings idle. If unavailable, disclose the topology and use the same eight logical CPUs for every entry. Pin every process and child process to the assigned CPUs. Publish affinity and frequency settings. No unrelated benchmark workload may run during measurement.

### RTL compilation time

Measure compilation independently for each track. Start with the identical, published XiangShan RTL input and configuration for every simulator. Record artifact hashes. Include simulator-specific frontend conversion or translation, model generation, C++ compilation, and linking. Time from the first simulator-specific processing until the runnable simulation executable is ready. Use the track's thread configuration. Allow up to eight CPUs for each complete build. Exclude common XiangShan design elaboration, simulator installation, dependency downloads, and unrelated setup.

If a simulator directly interprets its input and has no separate executable-generation phase, report `N/A (interpreted)`, describe the loading path, and report any separately measurable load time. For JIT or incremental compilation, disclose when work occurs, report the relevant compile and runtime times separately where possible, and state any limitations in comparison. Never hide JIT compilation inside an `N/A` entry.

Collect three timed builds per entry and track from equivalent clean build states. Disable caches such as ccache or clear them before each sample. Include commands, input hashes, tool versions, thread limits, and all samples. Report median and range. Compile speedup is Verilator's median build time divided by the candidate's median build time. If compilation is `N/A`, its speedup is also `N/A`. Keep build and simulation measurements separate.

### Batch regression track

Launch eight independent single-threaded processes concurrently, one per assigned logical CPU. Each runs the same CoreMark image from reset with Difftest enabled. All eight must pass independently. Start the external timer immediately before launching the first process and stop it after the last process exits. Divide the sum of the eight simulated cycle counts by this elapsed wall time to obtain **aggregate cycles per second**. Collect three fresh batches per entry.

### Iterative development track

Run one simulator process with eight simulation threads on the same CoreMark image as the batch track. The eight threads cooperate to advance one simulation. Time from process launch through exit. Collect three fresh runs per entry. Report wall time, simulated cycles, and cycles per second for every sample.

### Repetition and ranking

Perform an untimed correctness validation before measurement. Then collect three timed samples for every simulator in each applicable track. Run one entry at a time and interleave the simulator order across repetitions. For each passing entry, publish the run order, all three samples, and any external disruptions. Rerun disrupted samples using the same procedure for every entry.

For both tracks, rank by median cycles per second, highest first. Report median throughput and range over the three samples. Divide each candidate's unrounded median throughput by Verilator's median throughput in the same track and round for speedup. Batch throughput is aggregate cycles across all eight runs divided by batch wall time. Iterative throughput uses the single process's guest cycles divided by its wall time. Report compilation separately and never fold it into simulation speed.

Never select only the fastest sample or omit a slow run. A change to XiangShan, generated RTL, CoreMark image or arguments, checker, reference simulator, host, CPU allocation, or procedure starts a new round. Rebuild and fully retest every entry in each track it supports under the new conditions.

## 5. Publish evidence

**We publish only passing results.** Each track qualifies independently. If any required run does not pass, keep that track's result out of the leaderboard and `results/`. Leave a constructive comment on the tested commit in the contributor's pull request. Include the track, a reproducible command, the expected and observed behavior, and a short relevant log excerpt. Invite a follow-up commit and rerun the full track once the contributor is ready.

**Each commit on `main` contains only the latest published round.** After a full retest, replace both leaderboards and the contents of `results/` together in one commit. Remove superseded rows and files, including entries that no longer qualify. For each simulator and track, keep one set of measurements with all three timed samples.

For each passing simulator, maintainers publish a summary at `results/<id>/README.md` and link to it from each applicable leaderboard. Include the following evidence from the official measurements.

- **Sources.** Record the benchmark commit, simulator and dependency revisions and licenses, submodule status, CoreMark image and NEMU reference hashes, and patches.
- **Build.** Publish commands and configurations, generated RTL hashes, tool versions and flags, CPU limit, three clean build samples, median, range, compile speedup, and executable hashes. Explain any `N/A` values.
- **Host.** Record the CPU model and microcode, OS and kernel, memory, SMT and frequency policies, CPU affinity, date, run order, and timing method.
- **Correctness.** Show the Difftest outcome, guest UART output, and simulated cycle count for each process, including all eight in each batch.
- **Performance.** Publish all three timed samples for each passing track, including wall time and cycles per second, with median, range, and speedup. Use aggregate throughput for each batch. Identify untimed validations separately.

Keep compact log archives with the results and link large logs as durable public artifacts. Include SHA-256 digests and use immutable artifact names or URLs so links in earlier commits keep working. Remove credentials and personal information before publication. Keep generated RTL, compiled models, and workload binaries out of this repository.

To inspect an earlier round, browse the [history of `main`](https://github.com/Wolf-Tungsten/open-rtl-sim-bench/commits/main/) or run `git log --oneline main -- results/`. Use `git show <commit>:README.md` for both leaderboards, `git show <commit>:results/<id>/README.md` for a simulator's measurements, and `git show <commit>:RULES.md` for the rules in effect at the time.

Maintainers track XiangShan mainline and stable Verilator releases, refresh the workload periodically, and look for faster hosts. Complete a full retest before publishing each new round. A ranking applies only to its published workload, design, configuration, toolchain, and host. It makes no claim about general simulator compliance or an official CoreMark processor score.

If you [question a published result](CONTRIBUTING.md#question-a-published-result), please [open an issue](https://github.com/Wolf-Tungsten/open-rtl-sim-bench/issues/new) so maintainers can review the measurement.
