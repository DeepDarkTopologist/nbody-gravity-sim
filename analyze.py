#!/usr/bin/env python3
"""
analyze.py

Читает trajectory.txt (последовательность блоков n + n строк x y z vx vy vz M),
считает энергии, строит графики и анимацию.

Использование:
    python analyze.py
"""

import os
import sys
import numpy as np
import matplotlib.pyplot as plt
from matplotlib.animation import FuncAnimation, PillowWriter

# --- СИ-константы (должны совпадать с C++) ---
G_SI   = 6.67430e-11
AU     = 1.495978707e11
PARSEC = 3.0856775814913673e16
M_SUN  = 1.98892e30

TRAJ_FILE = "trajectory.txt"
OUT_PLOT  = "analysis.png"
OUT_ANIM  = "trajectory.gif"
SOFTENING = 1e8   # должен совпадать с main.cpp (softening в метрах)


def read_trajectory(filename):
    """Читает trajectory.txt: последовательность блоков (n, затем n строк)."""
    if not os.path.exists(filename):
        print(f"[read] {filename} not found")
        return []
    blocks = []
    with open(filename) as f:
        while True:
            line = f.readline()
            if not line:
                break
            line = line.strip()
            if not line:
                continue
            try:
                n = int(line)
            except ValueError:
                print(f"[read] bad header: {line}")
                break
            if n <= 0:
                break
            data = np.loadtxt(f, max_rows=n)
            if data.ndim == 1:
                data = data.reshape(1, -1)
            if data.shape[1] != 7:
                print(f"[read] expected 7 columns, got {data.shape[1]}")
                break
            x, y, z, vx, vy, vz, M = data.T
            blocks.append(dict(x=x, y=y, z=z, vx=vx, vy=vy, vz=vz, M=M, n=n))
    print(f"[read] {filename}: {len(blocks)} blocks, n={blocks[0]['n'] if blocks else 0}")
    return blocks


def kinetic_energy(s):
    return 0.5 * np.sum(s["M"] * (s["vx"]**2 + s["vy"]**2 + s["vz"]**2))


def potential_energy(s, G=G_SI, softening=SOFTENING):
    n = s["n"]
    if n < 2:
        return 0.0
    x, y, z, M = s["x"], s["y"], s["z"], s["M"]
    U = 0.0
    for i in range(n - 1):
        dx = x[i] - x[i+1:]
        dy = y[i] - y[i+1:]
        dz = z[i] - z[i+1:]
        r2 = dx*dx + dy*dy + dz*dz + softening*softening
        r = np.sqrt(r2)
        U -= G * M[i] * np.sum(M[i+1:] / r)
    return U


def total_energy(s, G=G_SI, softening=SOFTENING):
    return kinetic_energy(s) + potential_energy(s, G, softening)


def plot_analysis(blocks, out=OUT_PLOT):
    n_blocks = len(blocks)
    if n_blocks == 0:
        print("[plot] no blocks to plot")
        return

    # времена (условные: 0..100%)
    t = np.linspace(0, 100, n_blocks)

    E = np.array([total_energy(b) for b in blocks])
    T = np.array([kinetic_energy(b) for b in blocks])
    U = np.array([potential_energy(b) for b in blocks])

    fig, axes = plt.subplots(2, 2, figsize=(14, 10))
    fig.suptitle("Анализ trajectory.txt", fontsize=14)

    # 1. E, T, U от времени
    ax = axes[0, 0]
    ax.plot(t, E, label="E", color="black", linewidth=2)
    ax.plot(t, T, label="T", color="C0", alpha=0.7)
    ax.plot(t, U, label="U", color="C1", alpha=0.7)
    ax.set_xlabel("t, %")
    ax.set_ylabel("энергия, Дж")
    ax.set_title("Энергия vs время")
    ax.legend()
    ax.grid(alpha=0.3)

    # 2. Распределение скоростей (начало vs конец)
    ax = axes[0, 1]
    v_start = np.sqrt(blocks[0]["vx"]**2 + blocks[0]["vy"]**2 + blocks[0]["vz"]**2) / 1000
    v_end   = np.sqrt(blocks[-1]["vx"]**2 + blocks[-1]["vy"]**2 + blocks[-1]["vz"]**2) / 1000
    ax.hist(v_start, bins=30, alpha=0.6, label="start", density=True)
    ax.hist(v_end,   bins=30, alpha=0.6, label="end",   density=True)
    ax.set_xlabel("|v|, км/с")
    ax.set_ylabel("плотность")
    ax.set_title("Распределение скоростей")
    ax.legend()
    ax.grid(alpha=0.3)

    # 3. Положения (начало vs конец)
    ax = axes[1, 0]
    ax.scatter(blocks[0]["x"]/PARSEC, blocks[0]["y"]/PARSEC,
               s=10, alpha=0.5, label="start")
    ax.scatter(blocks[-1]["x"]/PARSEC, blocks[-1]["y"]/PARSEC,
               s=10, alpha=0.5, label="end")
    ax.set_aspect("equal")
    ax.set_xlabel("x, пк")
    ax.set_ylabel("y, пк")
    ax.set_title("Положения (проекция x-y)")
    ax.legend()
    ax.grid(alpha=0.3)

    # 4. Относительное изменение энергии
    ax = axes[1, 1]
    if abs(E[0]) > 0:
        dE = (E - E[0]) / abs(E[0]) * 100
        ax.plot(t, dE, color="C2", linewidth=2)
        ax.axhline(0, color="k", linewidth=0.8)
        ax.set_xlabel("t, %")
        ax.set_ylabel("ΔE/E₀, %")
        ax.set_title("Дрейф энергии")
        ax.grid(alpha=0.3)

    plt.tight_layout()
    plt.savefig(out, dpi=120)
    print(f"[plot] saved {out}")
    plt.close(fig)


def make_animation(blocks, out=OUT_ANIM):
    """Анимация положений в проекции x-y."""
    if len(blocks) == 0:
        print("[anim] no blocks")
        return

    # Определяем общий диапазон координат, чтобы оси не «прыгали»
    xs = np.concatenate([b["x"] for b in blocks]) / PARSEC
    ys = np.concatenate([b["y"] for b in blocks]) / PARSEC
    x_min, x_max = xs.min(), xs.max()
    y_min, y_max = ys.min(), ys.max()
    pad_x = 0.1 * (x_max - x_min + 1e-9)
    pad_y = 0.1 * (y_max - y_min + 1e-9)

    fig, ax = plt.subplots(figsize=(7, 7))
    ax.set_xlim(x_min - pad_x, x_max + pad_x)
    ax.set_ylim(y_min - pad_y, y_max + pad_y)
    ax.set_aspect("equal")
    ax.set_xlabel("x, пк")
    ax.set_ylabel("y, пк")
    ax.grid(alpha=0.3)
    title = ax.set_title("")

    scatter = ax.scatter([], [], s=10, c="C0", alpha=0.7)

    def init():
        scatter.set_offsets(np.empty((0, 2)))
        return (scatter,)

    def update(frame):
        b = blocks[frame]
        pts = np.column_stack([b["x"]/PARSEC, b["y"]/PARSEC])
        scatter.set_offsets(pts)
        title.set_text(f"Кадр {frame+1}/{len(blocks)}")
        return scatter, title

    anim = FuncAnimation(fig, update, frames=len(blocks),
                         init_func=init, blit=False, interval=100)

    if out.lower().endswith(".gif"):
        anim.save(out, writer=PillowWriter(fps=10))
        print(f"[anim] saved {out} (gif)")
    else:
        print(f"[anim] unsupported format: {out}")
    plt.close(fig)


def main():
    blocks = read_trajectory(TRAJ_FILE)
    if not blocks:
        print("[error] no data")
        return 1

    plot_analysis(blocks)
    make_animation(blocks)
    return 0


if __name__ == "__main__":
    sys.exit(main())