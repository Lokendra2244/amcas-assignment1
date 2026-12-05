"""Part E: SRAM vs STT-MRAM L2 on GAPBS bfs and sssp with gem5 (Tasks 1-4).

    python partE_gem5/run.py                       # tables from the report's gem5 outputs (outputs/)
    python partE_gem5/run.py --simulate            # re-run all six gem5 simulations (about 22 CPU-hours)
    python partE_gem5/run.py --simulate bfs_timing_sram bfs_timing_mram --jobs 2

Every run: gem5 X86 SE mode, configs/deprecated/example/se.py, 32 kB L1I/L1D, 8-way L2,
DDR4_2400_8x8, 4 GB, full program (no fast-forward), GAPBS kernel with -g 18 (2^18 vertices).
  SRAM L2:      2 MB, hit latency  7 cycles (from CACTI, Part B)
  STT-MRAM L2:  8 MB, hit latency 14 cycles (about the same area as 2 MB SRAM, Part C)
The binaries are bin/bfs and bin/sssp, the exact files used for the report (see bin/SHA256SUMS).
Writes results/partE/summary.json: IPC, L2 miss rate, simSeconds, speedups, and the AMAT check.
"""
import argparse
import re
import sys
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent / "scripts"))
import common  # noqa: E402

L2 = {"sram": ("2MB", 7), "mram": ("8MB", 14)}
CPU = {"o3": "X86O3CPU", "timing": "X86TimingSimpleCPU"}
RUNS = {f"{k}_{c}_{m}": (k, c, m) for k, c, m in [
    ("bfs", "o3", "sram"), ("bfs", "o3", "mram"), ("sssp", "o3", "sram"), ("sssp", "o3", "mram"),
    ("bfs", "timing", "sram"), ("bfs", "timing", "mram")]}
T_DRAM_CYCLES = 150          # AMAT illustration (an assumption, not a measured value)


def gem5_cmd(name: str, outdir: Path, scale: int = 18, extra=()) -> list:
    kernel, cpu, mem = RUNS[name]
    size, lat = L2[mem]
    g = common.GEM5_DIR
    return [g / "build/X86/gem5.opt", f"--outdir={outdir}", g / "configs/deprecated/example/se.py",
            f"--cpu-type={CPU[cpu]}", "--caches", "--l2cache", "--l1d_size=32kB", "--l1i_size=32kB",
            f"--l2_size={size}", "--l2_assoc=8", f"--l2-hit-latency={lat}",
            "--mem-type=DDR4_2400_8x8", "--mem-size=4GB", f"--cmd={HERE / 'bin' / kernel}", f"--options=-g {scale}", *extra]


def simulate(name: str, scale: int = 18) -> Path:
    outdir = common.out_dir("partE") / (name if scale == 18 else f"{name}_g{scale}")
    outdir.mkdir(parents=True, exist_ok=True)
    print(f"gem5 {name} -g {scale}: started", flush=True)
    common.run(gem5_cmd(name, outdir, scale), cwd=outdir, log=outdir / "gem5.log")
    print(f"gem5 {name}: done", flush=True)
    return outdir


def stats(path: Path) -> dict:
    text = (path / "stats.txt").read_text()

    def get(key):
        m = re.search(rf"^{re.escape(key)}\s+([\d.eE+-]+)", text, re.M)
        if not m:
            raise SystemExit(f"{path}/stats.txt: no {key}")
        return float(m.group(1))
    return {"ipc": round(get("system.cpu.ipc"), 4),
            "l2_miss_rate": get("system.l2.overallMissRate::total"),
            "l2_miss_rate_pct": round(get("system.l2.overallMissRate::total") * 100, 2),
            "sim_seconds": get("simSeconds"),
            "sim_insts": int(get("simInsts"))}


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--simulate", nargs="*", metavar="RUN", help=f"runs to simulate (default all): {list(RUNS)}")
    ap.add_argument("--jobs", type=int, default=1, help="gem5 runs at once")
    ap.add_argument("--scale", type=int, default=18, help="graph scale -g (report: 18; smaller for a quick test)")
    args = ap.parse_args()

    # stored report outputs, replaced by any run simulated now (at another scale, only the new runs count)
    source = {name: HERE / "outputs" / name for name in RUNS} if args.scale == 18 else {}
    if args.simulate is not None:
        todo = args.simulate or list(RUNS)
        with ThreadPoolExecutor(args.jobs) as pool:
            for name, outdir in zip(todo, pool.map(lambda n: simulate(n, args.scale), todo)):
                source[name] = outdir

    res = {name: stats(path) for name, path in source.items()}
    pairs = {"bfs_o3": ("bfs_o3_sram", "bfs_o3_mram"), "sssp_o3": ("sssp_o3_sram", "sssp_o3_mram"),
             "bfs_timing": ("bfs_timing_sram", "bfs_timing_mram")}
    speedup = {k: round(res[s]["sim_seconds"] / res[m]["sim_seconds"], 4)
               for k, (s, m) in pairs.items() if s in res and m in res}
    amat = {}
    for kernel in ("bfs", "sssp"):
        for mem, (_, lat) in L2.items():
            if f"{kernel}_o3_{mem}" in res:
                mr = res[f"{kernel}_o3_{mem}"]["l2_miss_rate"]
                amat[f"{kernel}_{mem}"] = round(lat + mr * T_DRAM_CYCLES, 2)
    common.save_summary("partE" if args.scale == 18 else f"partE_g{args.scale}", {
        "graph_scale": args.scale,
        "source": {k: str(v.relative_to(common.REPO)) if v.is_relative_to(common.REPO) else str(v)
                   for k, v in source.items()},
        "runs": res,
        "speedup_mram_over_sram": speedup,
        "amat_cycles_tdram150": amat,
    })


if __name__ == "__main__":
    main()
