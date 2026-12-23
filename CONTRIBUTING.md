# Contributing

Write issues, pull requests, documentation, and code comments in English. Read the [benchmark rules](RULES.md) before proposing a change.

## Propose a simulator

Open a [GitHub issue](https://github.com/Wolf-Tungsten/open-rtl-sim-bench/issues/new) with a link to the public source and license, the supported RTL input format, and the status of XiangShan Difftest support. Describe any missing features. A performance claim is optional.

To contribute an integration, fork the repository and open a pull request. From the root of your clone, set `id` to a short lowercase simulator name, `url` to its public HTTPS clone URL, and `revision` to a full commit ID.

```sh
git submodule add "$url" "simulators/$id"
git -C "simulators/$id" checkout --detach "$revision"
git add .gitmodules "simulators/$id"
git diff --cached --submodule=short
```

Add build instructions and any necessary glue code under `adapters/<id>/`. Explain how to generate the input from the pinned XiangShan sources and how the simulator connects to Difftest. List each required software dependency, its public source, license, exact revision, compiler version, flags, and environment variables. Include any C++ compiler, linker, runtime library, model generator, or plugin used in the simulation path. Keep changes to the common workload or reference in a separate proposal.

An accepted integration makes the simulator available for evaluation. A leaderboard entry requires a verified result.

## Submit a result

Once the first-round host and reference runs are published, provide evidence for the candidate and Verilator in one pull request. Include the tracks the simulator supports and compare against Verilator on the same round, host, CoreMark image, and CPU allocation.

- **Sources** — benchmark commit, simulator and dependency revisions and licenses, submodule status, CoreMark image and NEMU reference hashes, and patches.
- **Build** — exact commands and configurations for each track. Record generated RTL hashes, every tool and compiler version and flag, CPU limit, three clean build samples, median and range, compile speedup, and runnable executable hashes. For an interpreter, report `N/A` with an explanation.
- **Host** — CPU model and microcode, OS and kernel, memory, SMT policy, mapping and affinity of the eight logical CPUs, frequency policy, date, run order, and timing method.
- **Correctness** — complete stdout and stderr, exit status, Difftest evidence, and field-by-field comparison against Verilator for all eight batch processes and the single iterative process.
- **Performance** — three full-batch samples with wall time and aggregate cycles per second, plus three iterative samples with wall time and cycles per second. Report each metric's median, range, and speedup. Identify untimed correctness validations separately.

Keep a small Markdown summary under `results/<round>/<id>/`. Attach large logs as public, durable artifacts and include their SHA-256 digests. Remove any credentials and personal information before publishing. Keep generated RTL, compiled models, and workload binaries out of this repository.

Maintainers will check licenses, pins, integration, and logs, then reproduce qualifying entries on the designated host. The leaderboard links to reviewed evidence. When XiangShan, the workload, or the host changes, every entry must be rebuilt and retested in both tracks under the new conditions. Previous measurements do not carry over to the new ranking. Report a discrepancy in an issue with the round, commit, affected field, and reproducer.

## Change the rules

Open a proposal explaining which comparisons would change and why. Apply accepted changes to a new round and keep prior evidence available under its original rules.
