# Contributing

Write issues, pull requests, documentation, and code comments in English. Read the [benchmark rules](RULES.md) before proposing a change.

## Propose a simulator

Open a [GitHub issue](https://github.com/Wolf-Tungsten/open-rtl-sim-bench/issues/new) with a link to the public source and license, the supported RTL input format, and the status of XiangShan Difftest support. Describe any missing features. A performance claim is optional.

To contribute an integration, fork the repository and open a pull request. Submit exactly one directory for the simulator under `simulators/<id>/`. Use a short lowercase `id`, the public HTTPS clone URL for `url`, and a full upstream commit ID for `revision`.

Use this layout. The upstream simulator repository is a required submodule. All integration files and helper scripts belong in the parent entry directory, beside the submodule.

```text
simulators/<id>/
├── how-to.md       # required
├── upstream/       # required Git submodule at an exact commit
├── adapter/        # optional open-source integration code
├── patches/        # optional patches, with their purpose documented
└── scripts/        # optional source scripts
```

Add the submodule from the repository root.

```sh
mkdir -p "simulators/$id"
git submodule add "$url" "simulators/$id/upstream"
git -C "simulators/$id/upstream" checkout --detach "$revision"
git add .gitmodules "simulators/$id"
git diff --cached --submodule=short
```

Every entry must include `simulators/<id>/how-to.md`. It is the user-facing build and run guide, written in English. State which leaderboard tracks the entry supports. Give copyable commands to build from the pinned sources on a local host and run the pinned CoreMark workload with Difftest for every claimed track. Explain how the XiangShan input is generated, how the simulator connects to Difftest, the required thread settings, and what successful output to check. List each build and runtime dependency with its public source, license, exact revision or version, compiler and linker, flags, and required environment variables. Cover C++ compilers, runtime libraries, model generators, and plugins. Do not rely on files or tools that are absent from the submitted directory or the documented public prerequisites.

Submissions must build and run directly on the benchmark host from source. Container, Docker, OCI, and virtual-machine images are not accepted as simulator submissions or measurement environments. A container-only build or run path does not qualify. A prebuilt candidate executable cannot replace building the simulator from its pinned source submodule. A Dockerfile may be supplemental, but it cannot replace the local source build and run commands in `how-to.md`. The pinned guest workload and Difftest reference inputs remain the ones specified by the benchmark rules. Keep generated RTL and executables out of the pull request. Keep changes to the common workload or reference in a separate proposal.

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
