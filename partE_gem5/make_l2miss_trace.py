"""Record the L2 miss stream for Part D: gem5 CommMonitor on the L2 memory-side port.

    python partE_gem5/make_l2miss_trace.py [--kernel bfs] [--scale 18] [--maxinsts N]

Runs the Part E SRAM baseline (O3, 2 MB L2, 7 cycles) with --l2-trace (env/patches/gem5-l2-hit-latency.patch),
decodes the protobuf packet trace with gem5's util/protolib.py, and writes results/partE/trace/l2miss.trace
in the handout's format ("<addr> R|W", one request per line). Reads are the read-request commands that leave
the L2 (ReadReq, ReadSharedReq, ReadExReq, ReadCleanReq, HardPFReq); writes are the commands that carry data to
memory (WriteReq, WritebackDirty, WritebackClean, WriteClean, WriteLineReq); other commands (CleanEvict,
UpgradeReq, ...) carry no DRAM data access and are skipped.

The report's trace (partD_ramulator/l2miss.trace, 5,538 reads) came from a short run whose length was not
logged, so this regenerates a trace of the same kind, not that exact file.
"""
import argparse
import re
import subprocess
import sys
from collections import Counter
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent / "scripts"))
sys.path.insert(0, str(HERE))
import common  # noqa: E402
from run import gem5_cmd  # noqa: E402

READS = {"ReadReq", "ReadSharedReq", "ReadExReq", "ReadCleanReq", "HardPFReq"}
WRITES = {"WriteReq", "WritebackDirty", "WritebackClean", "WriteClean", "WriteLineReq"}


def mem_cmd_names(gem5: Path) -> list:
    """MemCmd::Command names in enum order (up to SwapResp, which covers every request a cache sends)."""
    text = (gem5 / "src/mem/packet.hh").read_text()
    body = re.search(r"enum Command\s*\{(.*?)\};", text, re.S).group(1)
    body = re.sub(r"//[^\n]*", "", body)
    names = []
    for item in body.split(","):
        name = item.strip()
        if not re.fullmatch(r"\w+", name):
            break                      # first explicit "= ..." value: stop before the numbering changes
        names.append(name)
        if name == "SwapResp":
            break
    return names


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--kernel", choices=["bfs", "sssp"], default="bfs")
    ap.add_argument("--scale", type=int, default=18)
    ap.add_argument("--maxinsts", type=int, help="stop after this many instructions (whole program if omitted)")
    args = ap.parse_args()

    out = common.out_dir("partE") / "trace"
    out.mkdir(parents=True, exist_ok=True)
    extra = ["--l2-trace=l2miss_trace.gz"] + ([f"--maxinsts={args.maxinsts}"] if args.maxinsts else [])
    cmd = gem5_cmd(f"{args.kernel}_o3_sram", out, args.scale, extra)
    print("gem5:", " ".join(map(str, cmd)), flush=True)
    common.run(cmd, cwd=out, log=out / "gem5.log")

    util = common.GEM5_DIR / "util"
    subprocess.run(["make", "--quiet", "-C", util, "packet_pb2.py"], check=True)
    sys.path.insert(0, str(util))
    import packet_pb2
    import protolib

    names = mem_cmd_names(common.GEM5_DIR)
    stream = protolib.openFileRd(str(out / "l2miss_trace.gz"))
    if stream.read(4).decode() != "gem5":
        raise SystemExit("not a gem5 packet trace")
    protolib.decodeMessage(stream, packet_pb2.PacketHeader())
    pkt, seen, lines = packet_pb2.Packet(), Counter(), []
    while protolib.decodeMessage(stream, pkt):
        name = names[pkt.cmd] if pkt.cmd < len(names) else f"cmd{pkt.cmd}"
        seen[name] += 1
        if name in READS:
            lines.append(f"{pkt.addr:#x} R")
        elif name in WRITES:
            lines.append(f"{pkt.addr:#x} W")
    (out / "l2miss.trace").write_text("\n".join(lines) + "\n")
    print(f"{len(lines)} requests -> {out / 'l2miss.trace'}; packets by command: {dict(seen)}")


if __name__ == "__main__":
    main()
