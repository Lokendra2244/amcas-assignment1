"""Part C: the same 2 MB L2 as STT-MRAM with NVSim (Tasks 1-4).

    python partC_nvsim/run.py

cache.cfg is NVSim's sample_STTRAM_cache.cfg set to the Part B cache (2 MB, 8-way, 512-bit words,
45 nm HP, 350 K, ReadEDP, sequential access). It is run with three cells:
  cells/stt_baseline.cell       handout cell: R_on/R_off = 3k/6k, reset current 200 uA   (Task 1, 2)
  cells/stt_tmr3.cell           R_on/R_off = 4k/12k                                      (Task 3)
  cells/stt_tmr3_reset100.cell  4k/12k and reset current 100 uA                          (Task 4)
Writes results/partC/summary.json (with SRAM/MRAM ratios if Part B has been run) and the NVSim outputs.
"""
import json
import re
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent / "scripts"))
import common  # noqa: E402

CELLS = ["stt_baseline", "stt_tmr3", "stt_tmr3_reset100"]


def num(pattern: str, text: str) -> float:
    m = re.search(pattern, text)       # first match: cache summary, then the data array section
    if not m:
        raise SystemExit(f"NVSim output: no match for {pattern!r}")
    return float(m.group(1))


def nvsim(cell: str) -> dict:
    out = common.out_dir("partC")
    cfg = re.sub(r"(?m)^-MemoryCellInputFile: .*$", f"-MemoryCellInputFile: {HERE / 'cells' / (cell + '.cell')}",
                 (HERE / "cache.cfg").read_text())
    (out / f"{cell}.cfg").write_text(cfg)
    text = common.run([common.NVSIM, out / f"{cell}.cfg"], cwd=out, log=out / f"{cell}.out")
    data_array = text[text.index("CACHE DATA ARRAY"):]
    return {
        "read_latency_ns": num(r"Cache Hit Latency\s*=\s*([\d.]+)ns", text),
        "write_latency_ns": num(r"Cache Write Latency\s*=\s*([\d.]+)ns", text),
        "read_energy_nJ": num(r"Cache Hit Dynamic Energy\s*=\s*([\d.]+)nJ", text),
        "write_energy_nJ": num(r"Cache Write Dynamic Energy\s*=\s*([\d.]+)nJ", text),
        "leakage_mW": num(r"Cache Total Leakage Power\s*=\s*([\d.]+)mW", text),
        "area_mm2": num(r"Total Area\s*=\s*([\d.]+)mm\^2", text),
        "data_bitline_latency_ps": num(r"Bitline Latency\s*=\s*([\d.]+)ps", data_array),
        "data_bitline_cell_write_energy_pJ": num(r"Bitline & Cell Write Energy\s*=\s*([\d.]+)pJ", data_array),
    }


def main():
    res = {cell: nvsim(cell) for cell in CELLS}
    base, tmr, reset = (res[c] for c in CELLS)
    summary = {"cells": res,
               "task3_change_pct": {k: round((tmr[k] / base[k] - 1) * 100, 2) for k in base},
               "task4_change_pct": {k: round((reset[k] / tmr[k] - 1) * 100, 2) for k in tmr}}
    partb = common.RESULTS / "partB" / "summary.json"
    if partb.exists():
        s = json.loads(partb.read_text())["task1"]
        sram = {"read_latency_ns": s["access_time_ns"], "write_latency_ns": s["access_time_ns"],
                "read_energy_nJ": s["read_energy_pJ"] / 1e3, "write_energy_nJ": s["write_energy_pJ"] / 1e3,
                "leakage_mW": s["leakage_mW"], "area_mm2": s["area_mm2"]}
        summary["task1_sram_cacti"] = sram
        summary["task1_mram_over_sram"] = {k: round(base[k] / v, 3) for k, v in sram.items()}
        summary["note"] = ("SRAM write latency = CACTI access time (CACTI reports one access time). "
                           "CACTI's leakage line is per bank (4 banks); NVSim's is for the whole cache.")
    common.save_summary("partC", summary)


if __name__ == "__main__":
    main()
