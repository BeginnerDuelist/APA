#!/usr/bin/env python3
"""
benchmark_mpi.py
Generează 2 grafice într-o singură imagine:
  1. Timp execuție vs Mărimea problemei (secvențial vs MPI 4 proc)
  2. Timp execuție vs Număr procese (problemă fixă)
"""

import subprocess
import re
import sys
import os
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
import numpy as np

# ============================================================
#  CONFIGURARE
# ============================================================
SEQ_SOURCE   = "e_secvential.c"
MPI_SOURCE   = "e_mpi.c"
SEQ_BIN      = "./e_secvential"
MPI_BIN      = "./e_mpi"
OUTPUT_FILE  = "grafice_mpi.png"

# Plot 1: marimea problemei variaza (REPEATS), procese MPI fixe
PROBLEM_SIZES = [1000, 5000, 10000, 30000, 50000]   # valori REPEATS
FIXED_PROCS   = 4                                    # procese MPI fixe pt plot 1

# Plot 2: procese variaza, problema fixa
FIXED_REPEATS = 10000                                # REPEATS fix pt plot 2
MPI_PROCS     = [1, 2, 4, 8]                         # configuratii procese

BENCH_RUNS    = 3    # rulari repetate pentru medie
# ============================================================


def compile_with_repeats(repeats):
    """Compilează ambele programe cu o valoare specifică de REPEATS."""
    for src, out in [(SEQ_SOURCE, SEQ_BIN), (MPI_SOURCE, MPI_BIN)]:
        with open(src, "r") as f:
            code = f.read()

        # Inlocuieste valoarea REPEATS
        patched = re.sub(r"#define REPEATS\s+\d+", f"#define REPEATS  {repeats}", code)

        tmp = f"_tmp_{out.replace('./', '')}.c"
        with open(tmp, "w") as f:
            f.write(patched)

        compiler = "gcc" if "secv" in out else "mpicc"
        result = subprocess.run(
            f"{compiler} -O2 -o {out} {tmp}",
            shell=True, capture_output=True, text=True
        )
        os.remove(tmp)
        if result.returncode != 0:
            print(f"  ❌ Eroare compilare {src}: {result.stderr.strip()}")
            sys.exit(1)


def run_cmd(cmd):
    try:
        result = subprocess.run(
            cmd, shell=True, capture_output=True, text=True, timeout=300
        )
        return result.stdout, result.returncode
    except subprocess.TimeoutExpired:
        return "", 1


def parse_time(output):
    match = re.search(r"Timp executie\s*=\s*([0-9.eE+\-]+)", output)
    return float(match.group(1)) if match else None


def avg_time(cmd, n=BENCH_RUNS):
    times = []
    for _ in range(n):
        out, code = run_cmd(cmd)
        if code == 0:
            t = parse_time(out)
            if t:
                times.append(t)
    return sum(times) / len(times) if times else None


def mpirun(np, bin=MPI_BIN):
    return f"mpirun --allow-run-as-root --oversubscribe -np {np} {bin}"


# ── Benchmark 1: Timp vs Mărimea problemei ──────────────────
def bench_problem_size():
    print("📐 Benchmark 1: Timp vs Mărimea problemei")
    print(f"   Secvențial vs MPI {FIXED_PROCS} procese\n")

    seq_times = []
    mpi_times = []

    for size in PROBLEM_SIZES:
        print(f"  REPEATS={size}...")
        compile_with_repeats(size)

        t_seq = avg_time(SEQ_BIN)
        t_mpi = avg_time(mpirun(FIXED_PROCS))

        seq_times.append(t_seq)
        mpi_times.append(t_mpi)
        print(f"    Secvențial: {t_seq:.4f}s  |  MPI {FIXED_PROCS} proc: {t_mpi:.4f}s")

    print()
    return seq_times, mpi_times


# ── Benchmark 2: Timp vs Număr procese ──────────────────────
def bench_num_procs():
    print(f"⚙️  Benchmark 2: Timp vs Număr procese")
    print(f"   REPEATS={FIXED_REPEATS} fix\n")

    compile_with_repeats(FIXED_REPEATS)
    times = []

    for np_val in MPI_PROCS:
        label = "Secvențial" if np_val == 1 else f"MPI {np_val} proc"
        cmd   = SEQ_BIN if np_val == 1 else mpirun(np_val)
        print(f"  {label}...", end=" ", flush=True)
        t = avg_time(cmd)
        times.append(t)
        print(f"{t:.4f}s")

    print()
    return times


# ── Grafice ──────────────────────────────────────────────────
def plot(seq_times, mpi_times, proc_times):
    BG     = "#0f1117"
    CARD   = "#1a1d27"
    C_SEQ  = "#f97b4f"   # portocaliu - secvential
    C_MPI  = "#4f9cf9"   # albastru   - mpi
    TEXT   = "#e8eaf0"
    MUTED  = "#6b7280"

    plt.rcParams.update({
        "figure.facecolor": BG, "axes.facecolor":  CARD,
        "axes.edgecolor":   MUTED, "axes.labelcolor": TEXT,
        "xtick.color":      TEXT,  "ytick.color":     TEXT,
        "text.color":       TEXT,  "grid.color":      "#2a2d3a",
        "grid.linestyle":   "--",  "grid.linewidth":  0.6,
        "font.family":      "sans-serif",
    })

    fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(14, 5))
    fig.suptitle(
        "Calculul lui e prin Serii Taylor — Comparatie Secvential vs OpenMPI",
        fontsize=13, fontweight="bold", color=TEXT, y=1.02
    )
    fig.patch.set_facecolor(BG)
    plt.subplots_adjust(wspace=0.35)

    # ── Plot 1: Timp vs Marimea problemei ───────────────────
    ax1.plot(PROBLEM_SIZES, seq_times, color=C_SEQ, marker="o",
             linewidth=2.5, markersize=7, label="Secvential", zorder=3)
    ax1.plot(PROBLEM_SIZES, mpi_times, color=C_MPI, marker="s",
             linewidth=2.5, markersize=7, label=f"MPI {FIXED_PROCS} procese", zorder=3)
    ax1.fill_between(PROBLEM_SIZES, seq_times, mpi_times,
                     alpha=0.08, color=C_SEQ)

    ax1.set_xlabel("Marimea problemei (REPEATS)", fontsize=10)
    ax1.set_ylabel("Timp executie (secunde)", fontsize=10)
    ax1.set_title("Timp vs Marimea Problemei", fontsize=11,
                  pad=12, color=TEXT, fontweight="bold")
    ax1.yaxis.grid(True, zorder=0); ax1.set_axisbelow(True)
    ax1.set_xticks(PROBLEM_SIZES)
    ax1.set_xticklabels([str(s) for s in PROBLEM_SIZES], rotation=15, fontsize=8)
    for x, ys, ym in zip(PROBLEM_SIZES, seq_times, mpi_times):
        ax1.annotate(f"{ys:.2f}s", (x, ys), textcoords="offset points",
                     xytext=(-5, 7), fontsize=7, color=C_SEQ)
        ax1.annotate(f"{ym:.2f}s", (x, ym), textcoords="offset points",
                     xytext=(-5, -14), fontsize=7, color=C_MPI)
    ax1.legend(fontsize=9, facecolor=CARD, edgecolor=MUTED, labelcolor=TEXT)

    # ── Plot 2: Timp vs Numar procese ───────────────────────
    labels_p = ["Secvential" if p == 1 else f"MPI\n{p} proc" for p in MPI_PROCS]
    x_pos    = np.arange(len(MPI_PROCS))
    colors_p = [C_SEQ if p == 1 else C_MPI for p in MPI_PROCS]

    bars = ax2.bar(x_pos, proc_times, width=0.5, color=colors_p,
                   edgecolor="none", zorder=3)
    ax2.set_xticks(x_pos)
    ax2.set_xticklabels(labels_p, fontsize=9)
    ax2.set_xlabel("Configuratie", fontsize=10)
    ax2.set_ylabel("Timp executie (secunde)", fontsize=10)
    ax2.set_title(f"Timp vs Numar Procese (REPEATS={FIXED_REPEATS})",
                  fontsize=11, pad=12, color=TEXT, fontweight="bold")
    ax2.yaxis.grid(True, zorder=0); ax2.set_axisbelow(True)
    for bar, val in zip(bars, proc_times):
        ax2.text(bar.get_x() + bar.get_width() / 2,
                 bar.get_height() + max(proc_times) * 0.01,
                 f"{val:.4f}s", ha="center", va="bottom", fontsize=8, color=TEXT)

    # Speedup annotations
    t_s = proc_times[0]
    for i, (p, t) in enumerate(zip(MPI_PROCS[1:], proc_times[1:]), 1):
        sp = t_s / t
        ax2.text(i, proc_times[i] / 2, f"x{sp:.2f}",
                 ha="center", va="center", fontsize=9,
                 color="white", fontweight="bold")

    plt.tight_layout()
    plt.savefig(OUTPUT_FILE, dpi=150, bbox_inches="tight",
                facecolor=BG, edgecolor="none")
    print(f"✅ Grafic salvat: {OUTPUT_FILE}")


# ── Main ─────────────────────────────────────────────────────
if __name__ == "__main__":
    print(f"Benchmark ({BENCH_RUNS} rulari/configuratie, se ia media)\n")
    print("=" * 50)

    seq_times, mpi_times = bench_problem_size()
    proc_times           = bench_num_procs()

    plot(seq_times, mpi_times, proc_times)
