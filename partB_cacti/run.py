"""Part B: 2 MB SRAM L2 with CACTI 7 (Tasks 1-4).

    python partB_cacti/run.py

Task 1 baseline (cache.cfg as given), Task 2 capacity sweep 256 kB-16 MB (size_sweep.png),
Task 3 objective comparison (pure delay / pure area / ED^2), Task 4 bitline hand check (0.38 R'C'L^2).
Writes results/partB/summary.json plus every CACTI input and output.
"""
import math
import re
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent / "scripts"))
import common  # noqa: E402

BASE_CFG = (HERE / "cache.cfg").read_text()
SIZES = [(256 << 10, "256 kB"), (512 << 10, "512 kB"), (1 << 20, "1 MB"), (2 << 20, "2 MB"),
         (4 << 20, "4 MB"), (8 << 20, "8 MB"), (16 << 20, "16 MB")]
# (name, "Optimize ED or ED^2" value, design-objective weights: delay, dyn power, leakage, cycle time, area)
OBJECTIVES = [("pure_delay", "NONE", "100:0:0:0:0"),
              ("pure_area", "NONE", "0:0:0:0:100"),
              ("ED2", "ED^2", "0:0:0:100:0")]     # the handout's setting (weights ignored with ED^2)

# Task 4 hand-calculation assumptions (report, Part B Task 4)
CELLS_PER_BITLINE = 512
C_CELL_F = 0.5e-15          # per-cell bitline capacitance
WIRE_W_M, WIRE_T_M = 45e-9, 90e-9
RHO_CU = 1.7e-8             # ohm m


def configure(size=None, opt=None, weights=None) -> str:
    s = BASE_CFG
    if size is not None:
        s = re.sub(r"(?m)^-size \(bytes\) \d+", f"-size (bytes) {size}", s)
    if opt is not None:
        s = re.sub(r'(?m)^-Optimize ED or ED\^2 \(ED, ED\^2, NONE\):\s*".*?"',
                   f'-Optimize ED or ED^2 (ED, ED^2, NONE): "{opt}"', s)
    if weights is not None:
        s = re.sub(r"(?m)^-design objective \(weight delay, dynamic power, leakage power, cycle time, area\)\s+[\d:]+",
                   f"-design objective (weight delay, dynamic power, leakage power, cycle time, area) {weights}", s)
    return s


def cacti(name: str, cfg: str) -> str:
    out = common.out_dir("partB")
    path = out / f"{name}.cfg"
    path.write_text(cfg)
    # CACTI reads its technology files relative to the working directory, so run it in its own folder.
    return common.run([common.CACTI_DIR / "cacti", "-infile", path], cwd=common.CACTI_DIR, log=out / f"{name}.out")


def num(pattern: str, text: str, nth: int = 0) -> float:
    found = re.findall(pattern, text)
    if len(found) <= nth:
        raise SystemExit(f"CACTI output: no match for {pattern!r}")
    return float(found[nth])


def main():
    plt = common.plt()
    out = common.out_dir("partB")

    # ---- Task 1 ----
    base = cacti("task1_baseline", BASE_CFG)
    t1 = {
        "access_time_ns": num(r"Access time \(ns\):\s*([\d.]+)", base),
        "cycle_time_ns": num(r"Cycle time \(ns\):\s*([\d.]+)", base),
        "read_energy_pJ": round(num(r"Total dynamic read energy per access \(nJ\):\s*([\d.]+)", base) * 1e3, 3),
        "write_energy_pJ": round(num(r"Total dynamic write energy per access \(nJ\):\s*([\d.]+)", base) * 1e3, 3),
        "leakage_mW": num(r"Total leakage power of a bank \(mW\):\s*([\d.]+)", base),
        "area_mm2": round(math.prod(map(float, re.search(r"Cache height x width \(mm\):\s*([\d.]+) x ([\d.]+)",
                                                         base).groups())), 3),
        "Ndwl": int(num(r"Best Ndwl\s*:\s*(\d+)", base)),
        "Ndbl": int(num(r"Best Ndbl\s*:\s*(\d+)", base)),
        "Nspd": num(r"Best Nspd\s*:\s*([\d.]+)", base),
    }

    # ---- Task 2 ----
    sweep = {}
    for size, label in SIZES:
        text = cacti(f"task2_{size}", configure(size=size))
        sweep[label] = num(r"Access time \(ns\):\s*([\d.]+)", text)
    xs = [math.log2(s) for s, _ in SIZES]
    ys = list(sweep.values())
    plt.figure(figsize=(8, 5))
    plt.plot(xs, ys, marker="o", color="#d60064", linewidth=2)
    for x, y, (_, label) in zip(xs, ys, SIZES):
        plt.annotate(label, (x, y), textcoords="offset points", xytext=(0, 10), ha="center")
    plt.title("SRAM L2 access time vs log2(capacity)", fontsize=14)
    plt.xlabel("log2(capacity in bytes)", fontsize=12)
    plt.ylabel("Access time (ns)", fontsize=12)
    plt.grid(True, linestyle="--", alpha=0.7)
    plt.tight_layout()
    plt.savefig(out / "size_sweep.png", dpi=300)
    plt.close()

    # ---- Task 3 ----
    objectives = {}
    for name, opt, weights in OBJECTIVES:
        text = cacti(f"task3_{name}", configure(opt=opt, weights=weights))
        objectives[name] = {"Ndwl": int(num(r"Best Ndwl\s*:\s*(\d+)", text)),
                            "Ndbl": int(num(r"Best Ndbl\s*:\s*(\d+)", text)),
                            "Nspd": num(r"Best Nspd\s*:\s*([\d.]+)", text),
                            "access_time_ns": num(r"Access time \(ns\):\s*([\d.]+)", text),
                            "read_energy_pJ": round(num(r"Total dynamic read energy per access \(nJ\):\s*([\d.]+)",
                                                        text) * 1e3, 3),
                            "area_mm2": round(math.prod(map(float, re.search(
                                r"Cache height x width \(mm\):\s*([\d.]+) x ([\d.]+)", text).groups())), 3)}

    # ---- Task 4 ---- (first occurrence of each delay = data array)
    t4 = {
        "htree_in_ns": num(r"H-tree input delay \(ns\):\s*([\d.]+)", base),
        "decoder_wordline_ns": num(r"Decoder \+ wordline delay \(ns\):\s*([\d.]+)", base),
        "bitline_ns": num(r"Bitline delay \(ns\):\s*([\d.]+)", base),
        "sense_amp_ns": num(r"Sense Amplifier delay \(ns\):\s*([\d.e-]+)", base),
        "htree_out_ns": num(r"H-tree output delay \(ns\):\s*([\d.]+)", base),
        "subarray_height_mm": num(r"Subarray Height \(mm\):\s*([\d.]+)", base),
        "subarray_length_mm": num(r"Subarray Length \(mm\):\s*([\d.]+)", base),
    }
    length_um = t4["subarray_height_mm"] * 1e3
    pitch_um = length_um / CELLS_PER_BITLINE
    c_per_um = C_CELL_F / pitch_um
    r_per_um = RHO_CU / (WIRE_W_M * WIRE_T_M) * 1e-6
    t_hand = 0.38 * r_per_um * c_per_um * length_um ** 2
    t4.update({"hand_length_um": round(length_um, 3), "hand_pitch_um": round(pitch_um, 4),
               "hand_C_fF_per_um": round(c_per_um * 1e15, 4), "hand_R_ohm_per_um": round(r_per_um, 3),
               "hand_bitline_ns": round(t_hand * 1e9, 4),
               "cacti_over_hand": round(t4["bitline_ns"] / (t_hand * 1e9), 2)})

    common.save_summary("partB", {"task1": t1, "task2_access_time_ns": sweep, "task3": objectives, "task4": t4})


if __name__ == "__main__":
    main()
