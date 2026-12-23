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

Add build instructions and any necessary glue code under `adapters/<id>/`. Explain how to generate the input from the pinned XiangShan sources and how the simulator connects to Difftest. List all dependencies, compiler versions, flags, and environment variables. Keep changes to the common workload or reference in a separate proposal.

An accepted integration makes the simulator available for evaluation. A leaderboard entry requires a verified result.

## Submit a result

Once the reference run is published, provide the following evidence for both the candidate and Verilator in one pull request.

- **Sources** — benchmark commit, simulator commits, license links, submodule status, workload and NEMU checksums, and any patches.
- **Build** — exact generation, compilation, and execution commands from a clean checkout. Include the compiler and tool versions, optimization settings, and a hash of each emulator executable.
- **Host** — CPU model, logical CPU used, SMT policy, memory, OS, kernel, and frequency policy. Include the date, run order, and timing method.
- **Correctness** — complete output from each run, process exit status, and the field-by-field comparison with Verilator. Preserve stdout and stderr, including diagnostics.
- **Performance** — guest cycles, elapsed wall time, and cycles per second for each sample. Report the median, range, and speedup. Identify the untimed validation separately.

Keep a small Markdown summary under `results/<round>/<id>/`. Attach large logs as public, durable artifacts and include their SHA-256 digests. Remove any credentials and personal information before publishing. Keep generated RTL, compiled models, and workload binaries out of this repository.

Maintainers will check the license, pins, integration, and logs, then reproduce qualifying entries on the designated host. The leaderboard links to the reviewed evidence. Report a discrepancy in an issue with the round, commit, affected field, and a reproducer.

## Change the rules

Open a proposal explaining which comparisons would change and why. Apply accepted changes to a new round and keep prior evidence available under its original rules.
