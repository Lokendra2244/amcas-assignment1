"""Part A: 6T SRAM read margin with ngspice (Tasks 1-4).

    python partA_ngspice/run.py

Runs the four decks in results/partA/, then writes summary.json and the report's four figures:
task2_plot.png, task2_plot_0.24u.png, task3_sweep_plot.png, task4_temp_plot.png.
"""
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent / "scripts"))
import common  # noqa: E402

import pandas as pd  # noqa: E402

DECKS = ["task1_task2_read.sp", "task3_vdd_sweep.sp", "task3_threshold.sp", "task4_temp85.sp"]
SA_OFFSET_V = 0.025          # sense-amplifier offset (Lecture 5)
LECTURE_REF_MV = 69.0        # reference dv from Lecture 1


def table(path: Path) -> pd.DataFrame:
    return pd.read_csv(path, sep=r"\s+")


def plot_q(plt, csv: Path, png: Path, width: str):
    df = table(csv)
    t = df["time"] * 1e9
    plt.figure(figsize=(8, 5))
    plt.plot(t, df["v(q)"], label="v(q)", color="red", linewidth=2)
    plt.plot(t, df["v(qb)"], label="v(qb)", color="blue", linewidth=2, linestyle="--")
    plt.title(f"SRAM internal nodes during read (access W = {width})")
    plt.xlabel("Time (ns)")
    plt.ylabel("Voltage (V)")
    plt.grid(True)
    plt.legend()
    plt.tight_layout()
    plt.savefig(png, dpi=300)
    plt.close()
    end = df.iloc[-1]
    return bool(end["v(q)"] > end["v(qb)"])       # True if the stored bit flipped


def main():
    out = common.out_dir("partA")
    for deck in DECKS:
        common.run([common.NGSPICE, "-b", HERE / deck], cwd=out, log=out / (Path(deck).stem + ".log"))

    plt = common.plt()
    rw = table(out / "task1_task2.txt").set_index("case")
    flip016 = plot_q(plt, out / "read_w016.csv", out / "task2_plot.png", "0.16 um")
    flip024 = plot_q(plt, out / "read_w024.csv", out / "task2_plot_0.24u.png", "0.24 um")

    sweep = table(out / "task3_sweep.txt")
    sweep["DV_mV"] = sweep["DV"] * 1e3
    plt.figure(figsize=(8, 5))
    plt.plot(sweep["VDD"], sweep["DV_mV"], marker="o", color="green", linewidth=2, label=r"$\Delta V(BL, BLB)$")
    plt.axhline(y=SA_OFFSET_V * 1e3, color="red", linestyle="--", label="25 mV sense-amp offset")
    plt.title(r"Bitline differential ($\Delta V$) vs supply voltage ($V_{DD}$)")
    plt.xlabel(r"$V_{DD}$ (V)")
    plt.ylabel(r"$\Delta V$ at 2.0 ns (mV)")
    plt.gca().invert_xaxis()
    plt.grid(True)
    plt.legend()
    plt.tight_layout()
    plt.savefig(out / "task3_sweep_plot.png", dpi=300)
    plt.close()

    fine = table(out / "task3_threshold.txt")
    above = fine[fine["DV"] >= SA_OFFSET_V].iloc[-1]
    below = fine[fine["DV"] < SA_OFFSET_V].iloc[0]
    v_cross = below["VDD"] + (SA_OFFSET_V - below["DV"]) / (above["DV"] - below["DV"]) * (above["VDD"] - below["VDD"])

    hot = table(out / "task4.txt").set_index("case")
    dv27, dv85 = rw.loc["w016", "dv_V"] * 1e3, hot.loc["t85", "dv_V"] * 1e3
    plt.figure(figsize=(6, 5))
    bars = plt.bar(["27 °C (Task 1)", "85 °C (Task 4)"], [dv27, dv85], color=["#1f77b4", "#ff7f0e"], width=0.5)
    plt.axhline(y=SA_OFFSET_V * 1e3, color="red", linestyle="--", label="25 mV sense-amp offset")
    for bar in bars:
        y = bar.get_height()
        plt.text(bar.get_x() + bar.get_width() / 2, y + 10, f"{y:.2f} mV", ha="center", va="bottom", fontweight="bold")
    plt.title(r"Read margin ($\Delta V$) vs temperature")
    plt.ylabel(r"$\Delta V$ at 2.0 ns (mV)")
    plt.ylim(0, max(dv27, dv85) * 1.17)
    plt.grid(axis="y", linestyle="--", alpha=0.7)
    plt.legend()
    plt.tight_layout()
    plt.savefig(out / "task4_temp_plot.png", dpi=300)
    plt.close()

    common.save_summary("partA", {
        "task1_dv_mV": round(dv27, 2),
        "task1_ratio_to_lecture_69mV": round(dv27 / LECTURE_REF_MV, 2),
        "task2_qmax_w016_mV": round(rw.loc["w016", "qmax_V"] * 1e3, 1),
        "task2_qmax_w024_mV": round(rw.loc["w024", "qmax_V"] * 1e3, 1),
        "task2_flipped_w016": flip016,
        "task2_flipped_w024": flip024,
        "task3_dv_mV_by_vdd": {f"{v:.2f}": round(d, 2) for v, d in zip(sweep["VDD"], sweep["DV_mV"])},
        "task3_dv_at_0p60V_mV": round(float(sweep["DV_mV"].iloc[-1]), 2),
        "task3_bracket_above": {"VDD": round(float(above["VDD"]), 2), "dv_mV": round(above["DV"] * 1e3, 4)},
        "task3_bracket_below": {"VDD": round(float(below["VDD"]), 2), "dv_mV": round(below["DV"] * 1e3, 4)},
        "task3_vdd_at_25mV_V": round(float(v_cross), 3),
        "task4_dv_85C_mV": round(dv85, 2),
        "task4_drop_mV": round(dv27 - dv85, 2),
        "task4_drop_pct": round((dv27 - dv85) / dv27 * 100, 2),
    })


if __name__ == "__main__":
    main()
