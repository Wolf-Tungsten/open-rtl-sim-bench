# Contributing

## Submit a simulator

**We accept simulator submissions only through pull requests. Submit exactly one simulator per PR.** You can enter either track or both in the same PR. Submissions are welcome before the first round opens. No prior issue or performance report is required.

**The complete simulator and toolchain must be open source.** Anyone must be able to inspect, modify, build, run, and redistribute the simulator under an open-source license. This covers the simulation engine, adapters, code generators, plugins, runtime libraries, and build tools, including the C++ compiler and linker. Entries that wrap a closed engine or depend on a binary-only component or private service don't qualify. See the [licensing and source requirements](RULES.md#1-who-can-enter).

Write pull requests, issues, documentation, and code comments in English.

### Add the source

Fork this repository and create a branch for your simulator. Add one directory under `simulators/<id>/`. Keep the integration files alongside the upstream submodule.

```text
simulators/<id>/
├── how-to.md       # required local build and run guide
├── upstream/       # required public Git submodule pinned to a commit
├── adapter/        # optional open-source integration code
├── patches/        # optional patches, with their purpose documented
└── scripts/        # optional helper scripts
```

From the repository root, set `id` to a short lowercase name, `url` to the public HTTPS clone URL, and `revision` to the full upstream commit ID. Then run the following commands.

```sh
mkdir -p "simulators/$id"
git submodule add "$url" "simulators/$id/upstream"
git -C "simulators/$id/upstream" checkout --detach "$revision"
```

The simulator must build from source and run directly on the benchmark host. We don't accept prebuilt simulator executables, Docker or other container images, or virtual machine images. A supplemental Dockerfile is fine if the local instructions work without it. Use the [pinned CoreMark image and NEMU reference](RULES.md#2-what-stays-fixed). Propose any changes to these shared inputs separately.

### Write `how-to.md`

Include everything another person needs to build and run your entry locally.

- **Tracks.** State whether you enter batch regression, iterative development, or both. Give the process and thread settings for each track.
- **Dependencies.** List public source URLs, versions or commits, and licenses for all build and runtime dependencies. Include compiler and linker versions, flags, and environment variables.
- **Build and run.** Give copyable commands to build the pinned simulator, generate the XiangShan input, connect Difftest, and run CoreMark for each track. Explain any patches or adapters.
- **Correctness.** Show how to verify that Difftest passed, capture the guest's UART bytes separately from host messages, and read the simulated cycle count equivalent to `Guest cycle spent`. Seed control is optional. See the [three correctness checks](RULES.md#3-pass-the-correctness-gate).

### Open the pull request

Stage the submodule, guide, and any integration files. Check that the diff includes the pinned upstream commit and excludes generated RTL, executables, and unrelated changes.

```sh
git add .gitmodules "simulators/$id"
git diff --cached --submodule=short
```

Commit and push your branch, then open a pull request against `main`. Link the upstream repository and license, identify the tracks you support, and point reviewers to your `how-to.md`.

**Performance data is optional and for reference only.** If you have local measurements, feel free to include them in the PR description with the track, host CPU, and commands you used. We don't accept standalone score submissions. Please leave the leaderboard tables and `results/` to the maintainers.

## Review and feedback

**Project maintainers measure and publish all official results.** We review the source and licenses, build each simulator from its pinned commit, and measure compilation and simulation on the same host we use for Verilator. We evaluate each track independently. We [publish a result and its supporting data](RULES.md#5-publish-evidence) only after every required run for that track passes.

If a run doesn't pass, we'll comment on the exact commit we tested in your PR. We'll share the command, what we expected, what we observed, and a short log excerpt. You're welcome to push a fix to the same PR and ask for a rerun.

## Question a published result

If a published number looks wrong or you have questions about how we measured it, please [open a GitHub issue](https://github.com/Wolf-Tungsten/open-rtl-sim-bench/issues/new). Link to the result or identify the simulator, track, and metric. For an earlier result, link to the relevant commit in the [history of `main`](https://github.com/Wolf-Tungsten/open-rtl-sim-bench/commits/main/). Tell us what looks unexpected. Logs, calculations, or reproduction steps are welcome if available. You can raise a concern without rerunning the benchmark yourself.

## Change the rules

Open a proposal explaining which comparisons would change and why. Apply accepted changes to a new round. Earlier results and the rules used to produce them remain available in the history of `main`.
