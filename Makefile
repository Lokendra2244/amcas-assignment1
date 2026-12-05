# AMCAS Assignment 1: reproduce every number and figure in report/REPORT.md.
#
#   make container && make in-container     # recommended: build the tool image, run everything inside it
#   make tools venv && make all             # or natively (Linux, GCC >= 11, cmake, bison, flex, Python >= 3.10)
#
# Results go to results/<part>/; `make check` compares them with the report.

PY      ?= $(if $(wildcard .venv/bin/python),.venv/bin/python,python3)
ENGINE  ?= $(shell command -v podman 2>/dev/null || command -v docker 2>/dev/null)
IMAGE   ?= amcas-a1
JOBS    ?= 8
GEM5_JOBS ?= 1

.PHONY: all partA partB partC partD partE partE-simulate trace check tools gem5 venv container container-gem5 \
        in-container clean

all: partA partB partC partD partE check

partA:                   ## ngspice: 6T SRAM read margin
	$(PY) partA_ngspice/run.py
partB:                   ## CACTI: 2 MB SRAM L2
	$(PY) partB_cacti/run.py
partC: partB             ## NVSim: 2 MB STT-MRAM L2 (uses Part B for the SRAM/MRAM ratios)
	$(PY) partC_nvsim/run.py
partD:                   ## Ramulator 2.1: L2 miss stream on DDR4
	$(PY) partD_ramulator/run.py
partE:                   ## gem5 tables from the report's stored gem5 outputs (seconds)
	$(PY) partE_gem5/run.py
partE-simulate:          ## re-run the six gem5 simulations (about 22 CPU-hours; needs gem5)
	$(PY) partE_gem5/run.py --simulate --jobs $(GEM5_JOBS)
trace:                   ## record a new L2 miss trace with gem5 (TRACE_ARGS="--maxinsts 2000000")
	$(PY) partE_gem5/make_l2miss_trace.py $(TRACE_ARGS)
check:                   ## compare results with the numbers printed in the report
	$(PY) scripts/compare_to_report.py

tools:                   ## native build of ngspice, CACTI, NVSim, Ramulator, GAPBS into tools/
	JOBS=$(JOBS) PYTHON=$(PY) env/build_tools.sh
gem5:                    ## native build of gem5 into tools/gem5
	JOBS=$(JOBS) env/build_gem5.sh
venv:                    ## Python packages into .venv
	python3 -m venv .venv && .venv/bin/pip install -r requirements.txt

container:               ## tool image (about 10 min)
	$(ENGINE) build -f env/Containerfile --build-arg JOBS=$(JOBS) -t $(IMAGE) .
container-gem5:          ## tool image + gem5 (about 1 h)
	$(ENGINE) build -f env/Containerfile --target gem5 --build-arg JOBS=$(JOBS) -t $(IMAGE)-gem5 .
in-container:            ## run `make all` (or TARGET=...) inside the image
	scripts/in_container.sh $(IMAGE) make $(or $(TARGET),all)

clean:
	rm -rf results
