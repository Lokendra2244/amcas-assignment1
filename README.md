# AMCAS Assignment 1: Simulating Memory, Devices to Systems

Reproduction package for the report [report/REPORT.pdf](report/REPORT.pdf) (exported from its Obsidian
source [report/REPORT.md](report/REPORT.md) on 2026-09-12)
(ECE2.414 Advanced Memory Circuits and Systems, IIIT Hyderabad, Monsoon 2026; Lokendra Singh Kanawat, 2025702008).

The design question is whether the 2 MB L2 cache should be SRAM or STT-MRAM. Five tools carry it from
the bitcell to the application: ngspice (A), CACTI (B), NVSim (C), Ramulator 2.1 (D) and gem5 (E).
Every number and figure in the report is produced by the scripts here, with the exact tool versions used
for the report pinned in [env/versions.env](env/versions.env).

## Quick start

With podman or docker:

```bash
make container        # build the tool image (Ubuntu 24.04; about 10 min)
make in-container     # run Parts A-E and compare with the report (about 1 min)
```

The last line of the output should read `114 of 114 report numbers reproduced`. The side-by-side table
is written to `results/comparison.md`, and each part's outputs and figures to `results/<part>/`.

Without containers (Linux with GCC >= 11, make, cmake >= 3.14, bison, flex, git, curl, Python >= 3.10):

```bash
make tools venv       # build the tools into tools/ and the Python packages into .venv/
make all
```

## What each part reproduces

| Part | Tool | Script | Report content | Outputs in `results/` |
|---|---|---|---|---|
| A | ngspice 47 | [partA_ngspice/run.py](partA_ngspice/run.py) | Task 1 dv at 2 ns; Task 2 peak v(q) at W = 0.16 / 0.24 um; Task 3 VDD sweep and the 25 mV crossing; Task 4 dv at 85 C; Figures 1-3 | `partA/` (`task2_plot*.png`, `task3_sweep_plot.png`, `task4_temp_plot.png`) |
| B | CACTI 7 | [partB_cacti/run.py](partB_cacti/run.py) | Task 1 baseline; Task 2 capacity sweep; Task 3 Ndwl/Ndbl/Nspd per objective; Task 4 bitline delay vs 0.38 R'C'L^2; Figure 4 | `partB/` (`size_sweep.png`, all CACTI inputs and outputs) |
| C | NVSim | [partC_nvsim/run.py](partC_nvsim/run.py) | Task 1 SRAM vs STT-MRAM table; Task 2 TMR 4k/12k; Task 3 reset current 100 uA | `partC/` |
| D | Ramulator 2.1 | [partD_ramulator/run.py](partD_ramulator/run.py) | Task 1 baseline; Task 2 FCFS; Task 3 ChRaBaRoCo; Task 4 two channels | `partD/` (full stats per run) |
| E | gem5 | [partE_gem5/run.py](partE_gem5/run.py) | Tasks 1-3 IPC, L2 miss rate, simSeconds, speedups; Task 4 AMAT | `partE/` |

Run one part with `make partA` (etc.), or `make in-container TARGET=partA`.

**Part E** takes about 22 CPU-hours to simulate, so by default `make partE` builds its tables from the
report's own gem5 outputs ([partE_gem5/outputs/](partE_gem5/outputs/), `stats.txt` and `config.ini` of
each run). To simulate them again:

```bash
make container-gem5                                     # image with gem5 (about 1 h to build)
make in-container IMAGE=amcas-a1-gem5 TARGET="partE-simulate GEM5_JOBS=6 check"
```

For a quick test of the gem5 setup, `python partE_gem5/run.py --simulate --scale 10 --jobs 6` runs all six
configurations on a 2^10-vertex graph in under a minute (results in `results/partE_g10/`, not compared with
the report). The `config.ini` these runs produce matches the report's runs line for line, apart from file
paths, user IDs and the graph scale.

The six runs are listed in `partE_gem5/run.py`. Each uses gem5 X86 SE mode with `se.py`, 32 kB L1I and L1D,
an 8-way L2 (2 MB at 7 cycles, or 8 MB at 14 cycles), DDR4_2400_8x8 and 4 GB, and runs the whole program
with `-g 18` (no fast-forward). The GAPBS binaries are the exact files used for the report
([partE_gem5/bin/](partE_gem5/bin/), checksums in `SHA256SUMS`).

## Tool versions and patches

| Tool | Version | Change |
|---|---|---|
| ngspice | 47 (release tarball, SHA-256 checked) | none |
| CACTI | 7.0, HewlettPackard/cacti `1ffd8dfb` | none |
| NVSim | SEAL-UCSB/NVSim `6334d00c` | [nvsim-makefile.patch](env/patches/nvsim-makefile.patch): `-std=c++11 -O3` |
| Ramulator | 2.1, CMU-SAFARI/ramulator2 `72427a1b` | [ramulator2-fcfs-scheduler.patch](env/patches/ramulator2-fcfs-scheduler.patch): adds the FCFS scheduler used in Part D Task 2 (always serves the oldest eligible request) |
| GAPBS | sbeamer/gapbs `2972aeb2` | built with `SERIAL=1` and `-static` for gem5 SE mode |
| gem5 | gem5/gem5 `f5c5a6e3` | [gem5-l2-hit-latency.patch](env/patches/gem5-l2-hit-latency.patch): `--l2-hit-latency` (sets the L2 tag, data and response latency) and `--l2-trace` (CommMonitor + MemTraceProbe on the L2 memory side, for the Part D trace) |

The container pins the base image by digest, takes every Ubuntu package from the Ubuntu snapshot archive of 2026-12-05 (`UBUNTU_SNAPSHOT` in [env/Containerfile](env/Containerfile)), and pins every Python package in [requirements.txt](requirements.txt). The build downloads the tool sources: ngspice from SourceForge (SHA-256 checked), the tools at fixed commits from GitHub, and Ramulator's yaml-cpp, fmt and nanobind at fixed tags.
[env/build_tools.sh](env/build_tools.sh) and [env/build_gem5.sh](env/build_gem5.sh) do the same builds
natively.

## Inputs

- `partA_ngspice/45nm_bulk.txt`: the course's 45 nm PTM BSIM4 card. `cell.sp` is the handout netlist,
  with the access-transistor width as a parameter (`WACC`) so that Task 2 needs no hand edit.
- `partB_cacti/cache.cfg`: the handout configuration (2 MB, 64 B lines, 8-way, 4 banks, 45 nm, 350 K, ED^2).
- `partC_nvsim/cache.cfg`: NVSim's `sample_STTRAM_cache.cfg` set to the same cache (ReadEDP, sequential
  access). `cells/` holds the handout cell and its two variants.
- `partD_ramulator/l2miss.trace`: the L2 miss stream from gem5's CommMonitor (5,538 requests, all reads).
  `run.py` converts it to Ramulator's `LD/ST <addr>` format, keeping the addresses and their order.

## Notes for readers checking the numbers

- **CACTI leakage is per bank.** CACTI prints "Total leakage power of a bank". Its source says power
  numbers are per bank (`uca.cc`, `UCA::compute_power_energy`), while its area covers the whole cache.
  The report's 562.632 mW is therefore one of the four banks, whereas NVSim's 433.932 mW covers the whole
  cache.
- **NVSim optimisation target.** NVSim accepts `ReadEDP` but not `ReadED2`; an unknown target makes it
  explore every design and append each one to a CSV file (several GB). The configuration here uses `ReadEDP`.
- **gem5 warm-up.** The handout suggests an atomic warm-up before switching to O3. The report's runs
  simulate the whole program in the detailed CPU model, with no warm-up and no fast-forward.
- **GAPBS binaries.** Rebuilding GAPBS from source gives binaries that differ byte-for-byte from the
  report's, so Part E uses the original binaries. `env/build_tools.sh` still builds GAPBS for anyone
  who wants to rebuild it.
- **Part D trace.** `partD_ramulator/l2miss.trace` is the file the report used, and it stays the input of
  record. [partE_gem5/make_l2miss_trace.py](partE_gem5/make_l2miss_trace.py) records a new one with the
  `--l2-trace` monitor (`make trace`, needs the gem5 image). With the same O3/2 MB configuration it starts
  with the same requests (0x61c0, 0x6200, 0x1f3e40) and gives about 5,000 reads per 2 M instructions. It
  is not byte-identical to the report's file, though: that file repeats 186 addresses back-to-back, which
  this gem5 build does not produce. The gem5 run and conversion that made the original were not logged.

## Repository layout

```
env/              Containerfile, build scripts, pinned versions, patches
partA_ngspice/    netlists and run.py        partB_cacti/      cache.cfg and run.py
partC_nvsim/      cache.cfg, cells/, run.py  partD_ramulator/  l2miss.trace and run.py
partE_gem5/       run.py, bin/ (GAPBS), outputs/ (report's gem5 stats)
scripts/          shared helpers, report_values.json, compare_to_report.py, in_container.sh
report/           REPORT.pdf, its source REPORT.md, and the figures
```

## References

- ngspice: ngspice.sourceforge.io; PTM BSIM4 model cards: ptm.asu.edu
- CACTI 7: R. Balasubramonian et al., ACM TACO 14(2), 2017
- NVSim: X. Dong, C. Xu, Y. Xie, N. P. Jouppi, IEEE TCAD 31(7), 2012
- Ramulator 2.0: H. Luo et al., IEEE CAL 23(1), 2024
- gem5: J. Lowe-Power et al., arXiv:2007.03152, 2020
- GAPBS: S. Beamer, K. Asanović, D. Patterson, arXiv:1508.03619, 2015
