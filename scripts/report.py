"""Verify an unpacked round and print the leaderboards or all samples."""

import argparse
import csv
import hashlib
from itertools import product
import json
from pathlib import Path
import re
import shlex
from statistics import median
import sys

from benchmark import CPUS, ENGINES, ROOT, SAMPLES, TRACKS, check_process, sha256


def check_build(directory, track, engine, digest):
    with (directory / "build.log").open() as log:
        command = shlex.split(log.readline())
    timings = (directory / "time.log").read_text()
    parallel = track == "iterative"
    expected = {"-j8", "NO_DIFF=0", "REF=Nemu", "EMU_THREADS=8" if parallel else "EMU_THREADS=0"}
    if (not expected.issubset(command) or f"/bin/{engine} " not in timings
            or re.findall(r"--threads (\d+)", timings) != (["8"] if parallel else [])
            or re.findall(r"--threads-dpi (\w+)", timings) != (["all"] if parallel else [])
            or re.findall(r"Exit status: (\d+)", timings) != ["0"] * (2 if engine == "verilator" else 1)):
        raise ValueError(f"Inconsistent build logs in {directory}")
    executable = directory / "emu"
    if not re.fullmatch("[0-9a-f]{64}", digest) or (executable.exists() and sha256(executable) != digest):
        raise ValueError(f"Invalid executable digest in {directory}")


def read_round(output):
    manifest = sha256(output / "inputs.sha256")
    references = {}
    records = []
    for sample, track, engine in product(SAMPLES, TRACKS, ENGINES):
        directory = output / sample / track / engine
        record = json.loads((directory / "sample.json").read_text())
        masks = [[cpu] for cpu in sorted(CPUS)] if track == "batch" else [sorted(CPUS)]
        if ((record["sample"], record["track"], record["engine"]) != (sample, track, engine)
                or record["inputs_sha256"] != manifest or record["thread_cpus"] != masks
                or len(record["exit_codes"]) != len(masks)
                or min(record["compile_ns"], record["run_ns"]) <= 0):
            raise ValueError(f"Inconsistent sample in {directory}")
        check_build(directory, track, engine, record["executable_sha256"])
        for worker, status in enumerate(record["exit_codes"]):
            cycles, uart = check_process(directory, worker, status)
            reference = references.setdefault(track, (cycles, uart))
            if ((cycles, uart) != reference or cycles != record["cycles_per_process"]
                    or hashlib.sha256(uart).hexdigest() != record["uart_sha256"]):
                raise ValueError(f"Incorrect cycles or UART in {directory}/{worker}")
        record["processes"] = len(masks)
        record["cycles_per_s"] = record["cycles_per_process"] * len(masks) * 1e9 / record["run_ns"]
        records.append(record)
    return sorted(records, key=lambda record: record["start_utc"])


def interval(values, digits):
    def format_value(value):
        return f"{value:,.{digits}f}"

    return f"{format_value(median(values))} ({format_value(min(values))}–{format_value(max(values))})"


def leaderboard(records, track):
    measurements = {}
    for engine in ENGINES:
        samples = [row for row in records if row["track"] == track and row["engine"] == engine
                   and row["sample"] != "validation"]
        measurements[engine] = ([row["cycles_per_s"] for row in samples],
                                [row["run_ns"] / 1e9 for row in samples],
                                [row["compile_ns"] / 1e9 for row in samples])
    base_rates, _, base_compiles = measurements["verilator"]
    print(f"\n{track}")
    print("| Rank | Simulator | Cycles/s | Speedup | Wall time (s) | RTL compile (s) | Compile speedup |")
    print("| ---: | --- | ---: | ---: | ---: | ---: | ---: |")
    order = sorted(ENGINES, key=lambda engine: median(measurements[engine][0]), reverse=True)
    for rank, engine in enumerate(order, 1):
        rates, runs, compiles = measurements[engine]
        print(f"| {rank} | {engine} | {interval(rates, 0)} | {median(rates) / median(base_rates):.2f}× "
              f"| {interval(runs, 3)} | {interval(compiles, 3)} | {median(base_compiles) / median(compiles):.2f}× |")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("output", type=Path, nargs="?", default=ROOT / ".work/round")
    parser.add_argument("--csv", action="store_true")
    args = parser.parse_args()
    records = read_round(args.output)
    if args.csv:
        fields = ["sample", "track", "engine", "start_utc", "compile_ns", "run_utc", "run_ns",
                  "processes", "cycles_per_process", "cycles_per_s", "executable_sha256"]
        writer = csv.DictWriter(sys.stdout, fields, extrasaction="ignore", lineterminator="\n")
        writer.writeheader()
        writer.writerows(records)
    else:
        for track in TRACKS:
            leaderboard(records, track)


if __name__ == "__main__":
    main()
