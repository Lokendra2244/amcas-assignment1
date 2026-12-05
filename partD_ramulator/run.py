"""Part D: the L2 miss stream on DDR4-3200 with Ramulator 2.1 (Tasks 1-4).

    python partD_ramulator/run.py                  # all four configurations
    python partD_ramulator/run.py --one baseline   # one configuration (used internally)

l2miss.trace (gem5 format: "<addr> R|W") is converted to Ramulator's LoadStoreTrace format
("LD|ST <addr>", same addresses, same order) and run with:
  baseline  FRFCFS, RoBaRaCoCh, 1 channel x 2 ranks, DDR4_8Gb_x8, DDR4_3200AA, open row
  fcfs      Task 2: scheduler FCFS (env/patches/ramulator2-fcfs-scheduler.patch)
  mapping   Task 3: address mapping ChRaBaRoCo
  2channel  Task 4: two channels, cache-line interleaved
Writes results/partD/summary.json and the full Ramulator stats per configuration.
"""
import argparse
import json
import os
import subprocess
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent / "scripts"))
import common  # noqa: E402

CONFIGS = ["baseline", "fcfs", "mapping", "2channel"]


def convert(src: Path, dst: Path) -> int:
    ops = {"R": "LD", "W": "ST"}
    lines = []
    for line in src.read_text().split("\n"):
        if line.strip():
            addr, op = line.split()
            lines.append(f"{ops[op]} {addr}")
    dst.write_text("\n".join(lines) + "\n")
    return len(lines)


def simulate(name: str, trace: Path) -> dict:
    import ramulator

    frontend = ramulator.frontend.LoadStoreTrace(clock_ratio=8, path=str(trace))
    ddr4 = ramulator.dram.DDR4(org_preset="DDR4_8Gb_x8", timing_preset="DDR4_3200AA", rank=2)
    ctrl = ramulator.controller.GenericDDR(
        dram=ddr4,
        scheduler=ramulator.scheduler.FCFS() if name == "fcfs" else ramulator.scheduler.FRFCFS(),
        refresh_manager=ramulator.refresh_manager.AllBank(),
        row_policy=ramulator.row_policy.Open(),
        addr_mapper=ramulator.addr_mapper.ChRaBaRoCo() if name == "mapping" else ramulator.addr_mapper.RoBaRaCoCh(),
    )
    mem = ramulator.memory_system.GenericDRAM(
        clock_ratio=3,
        controllers=[ctrl, ctrl] if name == "2channel" else [ctrl],
        channel_mapper=ramulator.channel_mapper.CacheLineInterleave(),
    )
    sim = ramulator.Simulation(frontend, mem)
    sim.run()
    return sim.stats


def totals(stats: dict) -> dict:
    ctrls = stats["memory_system"]["controller"]
    ctrls = ctrls if isinstance(ctrls, list) else [ctrls]
    reads = sum(c["num_read_reqs"] for c in ctrls)
    hits = sum(c["row_hits"] for c in ctrls)
    misses = sum(c["row_misses"] for c in ctrls)
    conflicts = sum(c["row_conflicts"] for c in ctrls)
    return {
        "completion_cycles": max(c["cycles"] for c in ctrls),
        "avg_read_latency_cycles": round(sum(c["avg_read_latency"] * c["num_read_reqs"] for c in ctrls) / reads, 2),
        "avg_read_latency_mean_of_channels": round(sum(c["avg_read_latency"] for c in ctrls) / len(ctrls), 2),
        "read_requests": reads,
        "write_requests": sum(c["num_write_reqs"] for c in ctrls),
        "row_hits": hits,
        "row_misses": misses,
        "row_conflicts": conflicts,
        "row_hit_rate_pct": round(hits / reads * 100, 2),                       # report's definition
        "row_hit_rate_of_classified_pct": round(hits / (hits + misses + conflicts) * 100, 2),
        "requests_per_channel": [c["num_read_reqs"] + c["num_write_reqs"] for c in ctrls],
    }


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--one", choices=CONFIGS)
    args = ap.parse_args()
    out = common.out_dir("partD")
    trace = out / "l2miss_loadstore.trace"

    if args.one:
        stats = simulate(args.one, trace)
        (out / f"{args.one}_stats.json").write_text(json.dumps(stats, indent=1, default=str) + "\n")
        return

    n = convert(HERE / "l2miss.trace", trace)
    print(f"{n} requests -> {trace}")
    env = dict(os.environ, PYTHONPATH=os.pathsep.join(filter(None, [str(common.RAMULATOR_PY),
                                                                    os.environ.get("PYTHONPATH")])))
    results = {}
    for name in CONFIGS:
        print(f"ramulator: {name}")
        subprocess.run([sys.executable, __file__, "--one", name], check=True, env=env, cwd=out,
                       stdout=open(out / f"{name}.log", "w"), stderr=subprocess.STDOUT)
        results[name] = totals(json.loads((out / f"{name}_stats.json").read_text()))
    b = results["baseline"]
    for name in CONFIGS[1:]:
        r = results[name]
        r["completion_change_pct"] = round((r["completion_cycles"] / b["completion_cycles"] - 1) * 100, 1)
        r["latency_change_pct"] = round((r["avg_read_latency_cycles"] / b["avg_read_latency_cycles"] - 1) * 100, 1)
    common.save_summary("partD", results)


if __name__ == "__main__":
    main()
