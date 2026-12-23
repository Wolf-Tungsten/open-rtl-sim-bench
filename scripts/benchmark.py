"""Run the XiangShan CoreMark round on Linux CPUs 0–7."""

import argparse
from contextlib import ExitStack
from datetime import datetime, timezone
import hashlib
import json
import os
from pathlib import Path
import re
import shlex
import shutil
import subprocess
import tempfile
import time


ROOT = Path(__file__).resolve().parents[1]
XS = ROOT / "designs/xiangshan"
RTL = XS / "build/rtl"
DPI = XS / "build/generated-src"
VERILATOR = ROOT / "simulators/verilator/upstream"
GRHSIM = ROOT / "simulators/grhsim/upstream"
IMAGE = XS / "ready-to-run/coremark-2-iteration.bin"
REF = XS / "ready-to-run/riscv64-nemu-interpreter-so"
CPUS = set(range(8))
TRACKS = ("batch", "iterative")
ENGINES = ("verilator", "grhsim")
SAMPLES = ("validation", "1", "2", "3")


def sha256(path):
    with path.open("rb") as stream:
        return hashlib.file_digest(stream, "sha256").hexdigest()


def check_sources(engines):
    sources = [XS]
    for engine in engines:
        if engine == "verilator":
            tool, version = VERILATOR / "bin/verilator", "Verilator 5.054"
            sources.append(VERILATOR)
        else:
            tool, version = GRHSIM / "bin/grhsim", "grhsim 0.3.1"
            sources.extend([GRHSIM, GRHSIM.parent / "difftest"])
        if subprocess.check_output([tool, "--version"], text=True).split()[:2] != version.split():
            raise ValueError(f"Expected {version} at {tool}")
    for path in sources:
        pin = subprocess.check_output(["git", "rev-parse", f":{path.relative_to(ROOT)}"], cwd=ROOT)
        if subprocess.check_output(["git", "rev-parse", "HEAD"], cwd=path) != pin:
            raise ValueError(f"Wrong submodule revision at {path}")
        if subprocess.check_output(["git", "status", "--porcelain", "--ignore-submodules=none"], cwd=path):
            raise ValueError(f"Uncommitted source changes at {path}")


def check_inputs(output):
    expected = {
        IMAGE: "c764afb8bfd69542620a4794b858867dd1e455efaac56c28eb477f1732f83e8e",
        REF: "dda75984fa4ad0116b9e8bc7f012c7fe98ec1383449f91f2f3e15f71de2967ff",
    }
    for path, digest in expected.items():
        if sha256(path) != digest:
            raise ValueError(f"Wrong input hash for {path}")
    for path in (RTL / "SimTop.sv", RTL / "SimTop.fir", DPI / "DifftestMacros.svh"):
        if not path.is_file():
            raise FileNotFoundError(f"Missing {path}, run make sim-verilog first")
    files = [path for folder in (RTL, DPI) for path in folder.rglob("*") if path.is_file()]
    manifest = "".join(f"{sha256(path)}  {path.relative_to(XS / 'build')}\n"
                       for path in sorted(files))
    output.mkdir(parents=True, exist_ok=True)
    hashes = output / "inputs.sha256"
    if hashes.exists():
        if hashes.read_text() != manifest:
            raise ValueError("Generated inputs changed during the round")
    else:
        hashes.write_text(manifest)
    return sha256(hashes)


def build(engine, track, directory):
    host = XS / "difftest" if engine == "verilator" else GRHSIM.parent / "difftest"
    with tempfile.TemporaryDirectory(dir=directory) as temporary:
        work = Path(temporary)
        source = work / "emu-src"
        shutil.copytree(host / "src/test/csrc/emu", source)
        subprocess.run(["patch", "--batch", "--fuzz=0", "-p1", "-i",
                        ROOT / "scripts/uart.patch"], cwd=source, check=True)
        command = [
            "make", "-C", str(host), "-j8", "emu", f"BUILD_DIR={work}",
            f"RTL_DIR={RTL}", f"GEN_CSRC_DIR={DPI}", f"GEN_VSRC_DIR={DPI}",
            f"EMU_CSRC_DIR={source}", "NUM_CORES=1", "WITH_CHISELDB=0",
            "WITH_CONSTANTIN=0", "WITH_DRAMSIM3=0", "NO_DIFF=0", "REF=Nemu",
            "EMU_TRACE=0", "EMU_SNAPSHOT=0", "EMU_COVERAGE=0", "OBJCACHE=",
            "EMU_THREADS=0" if track == "batch" else "EMU_THREADS=8",
        ]
        if engine == "verilator":
            command += [
                f"VERILATOR={VERILATOR}/bin/verilator", "CXX=clang++", "LINK=clang++",
                "OPT_FAST=-O3 -march=native -fno-strict-aliasing -fno-slp-vectorize",
            ]
        else:
            command += [
                "GRHSIM=1", f"GRHSIM_BIN={GRHSIM}/bin/grhsim", "GRHSIM_CXX=clang++",
                "CHISEL_TARGET=chirrtl", "GRHSIM_FIRRTL_LAYERS=Verification.Assert",
                "GRHSIM_THREADS_DPI=all", "EMU_OPTIMIZE=-O3 -march=native",
            ]
        with (directory / "build.log").open("w") as log:
            print(shlex.join(command), file=log, flush=True)
            start = time.monotonic_ns()
            subprocess.run(command, stdout=log, stderr=subprocess.STDOUT, check=True)
            elapsed = time.monotonic_ns() - start
        shutil.copy2(work / "emu", directory / "emu")
        shutil.copy2(work / "time.log", directory / "time.log")
    return elapsed


def check_process(directory, worker, status):
    log = (directory / f"{worker}.log").read_bytes().replace(b"$REPO_ROOT", bytes(ROOT))
    lines = log.splitlines()
    counts = re.findall(rb"Guest cycle spent:\s*([\d,]+)", log)
    if (status or b"Difftest enabled." not in log or log.count(b"HIT GOOD TRAP") != 1
            or b"The image is " + bytes(IMAGE) not in lines
            or b"The reference model is " + bytes(REF) not in lines
            or re.search(rb"mismatch|HIT BAD TRAP|ABORT", log, re.IGNORECASE)
            or len(counts) != 1):
        raise ValueError(f"Check Difftest and completion in {directory}/{worker}.log")
    uart = (directory / f"{worker}.uart").read_bytes()
    cycles = int(counts[0].replace(b",", b""))
    if not uart or not cycles:
        raise ValueError(f"Missing UART or cycle count for {directory}/{worker}")
    return cycles, uart


def pin_threads(process, cores):
    tasks = Path(f"/proc/{process.pid}/task")
    tids = sorted(int(path.name) for path in tasks.iterdir())
    if len(tids) != len(cores):
        raise RuntimeError(f"Expected {len(cores)} threads, found {len(tids)}. Check the process log.")
    for tid, cpu in zip(tids, cores):
        if not os.sched_getaffinity(tid) <= CPUS:
            raise RuntimeError("Thread outside CPUs 0–7")
        os.sched_setaffinity(tid, {cpu})
    masks = [os.sched_getaffinity(tid) for tid in tids]
    if masks != [{cpu} for cpu in cores]:
        raise RuntimeError(f"Unexpected thread affinity {masks}")
    return cores


def run(track, directory, reference):
    masks = [str(cpu) for cpu in sorted(CPUS)] if track == "batch" else ["0-7"]
    with ExitStack() as files:
        launches = []
        for worker, mask in enumerate(masks):
            log = files.enter_context((directory / f"{worker}.log").open("wb"))
            uart = files.enter_context((directory / f"{worker}.uart").open("wb"))
            command = ["taskset", "-c", mask, directory / "emu",
                       "-s", "1", "-i", IMAGE, "--diff", REF]
            launches.append(dict(args=command, stdout=log, stderr=subprocess.STDOUT,
                                 stdin=subprocess.DEVNULL, pass_fds=(uart.fileno(),),
                                 env=dict(os.environ, BENCH_UART_FD=str(uart.fileno()))))
        processes = []
        try:
            start = time.monotonic_ns()
            for launch in launches:
                processes.append(subprocess.Popen(**launch))
            time.sleep(1)
            affinity = [pin_threads(process, [worker] if track == "batch" else sorted(CPUS))
                        for worker, process in enumerate(processes)]
            statuses = [process.wait() for process in processes]
            elapsed = time.monotonic_ns() - start
        finally:
            for process in processes:
                if process.poll() is None:
                    process.kill()
                    process.wait()
    for worker, status in enumerate(statuses):
        result = check_process(directory, worker, status)
        if reference is None:
            reference = result
        if result != reference:
            raise ValueError(f"Guest cycles or UART differ from Verilator in {directory}/{worker}")
    return elapsed, reference, statuses, affinity


def measure(output, sample, track, engine):
    directory = output / sample / track / engine
    inputs = check_inputs(output)
    reference = None
    if sample != "validation" or engine != "verilator":
        baseline = output / "validation" / track / "verilator"
        record = json.loads((baseline / "sample.json").read_text())
        reference = record["cycles_per_process"], (baseline / "0.uart").read_bytes()
        if inputs != record["inputs_sha256"] or hashlib.sha256(reference[1]).hexdigest() != record["uart_sha256"]:
            raise ValueError("Verilator reference changed during the round")
    if sample != "validation" and not (output / "validation" / track / engine / "sample.json").is_file():
        raise ValueError(f"Validate {engine} on {track} before timing")
    directory.mkdir(parents=True)
    started = datetime.now(timezone.utc).isoformat()
    print(started, directory, "building", flush=True)
    compile_ns = build(engine, track, directory)
    digest = sha256(directory / "emu")
    print(f"Built in {compile_ns / 1e9:.3f} s, running CoreMark", flush=True)
    run_started = datetime.now(timezone.utc).isoformat()
    run_ns, (cycles, uart), statuses, affinity = run(track, directory, reference)
    record = dict(start_utc=started, sample=sample, track=track, engine=engine,
                  inputs_sha256=inputs, run_utc=run_started, thread_cpus=affinity,
                  executable_sha256=digest, compile_ns=compile_ns, run_ns=run_ns,
                  cycles_per_process=cycles, exit_codes=statuses,
                  uart_sha256=hashlib.sha256(uart).hexdigest())
    (directory / "sample.json").write_text(json.dumps(record, indent=2) + "\n")
    print(f"Passed {len(statuses)} × {cycles} cycles in {run_ns / 1e9:.3f} s", flush=True)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--output", type=Path, default=ROOT / ".work/round")
    parser.add_argument("--sample", choices=SAMPLES)
    parser.add_argument("--track", choices=TRACKS)
    parser.add_argument("--engine", choices=ENGINES)
    args = parser.parse_args()
    os.sched_setaffinity(0, CPUS)
    if os.sched_getaffinity(0) != CPUS:
        raise RuntimeError("All CPUs 0–7 are required")
    os.environ.update(NOOP_HOME=str(XS), VERILATOR_ROOT=str(VERILATOR),
                      CCACHE_DISABLE="1", VERILATOR_NUMA_STRATEGY="none", LC_ALL="C")
    for key in ("PGO_WORKLOAD", "PGO_CFLAGS", "PGO_LDFLAGS", "GRHSIM_MODEL_DIR"):
        os.environ.pop(key, None)
    samples = [args.sample] if args.sample else SAMPLES
    tracks = [args.track] if args.track else TRACKS
    engines = [args.engine] if args.engine else ENGINES
    check_sources(engines)
    for sample in samples:
        for track in tracks:
            for engine in (engines[::-1] if sample == "2" else engines):
                measure(args.output.absolute(), sample, track, engine)


if __name__ == "__main__":
    main()
