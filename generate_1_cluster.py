#!/usr/bin/env python3
"""
generate.py

Генерирует start.txt в СИ (м, м/с, кг).
Перезаписывает файл, если он существует.
"""

import os
import numpy as np

# --- СИ-константы ---
G_SI   = 6.67430e-11              # м³/(кг·с²)
PARSEC = 3.0856775814913673e16    # м
M_SUN  = 1.98892e30               # кг

# --- параметры скопления ---
N_STARS     = 200
BOX_SIZE    = 10.0 * PARSEC                 # 10 пк
MASS_RANGE  = (0.5 * M_SUN, 2.0 * M_SUN)
VEL_SCALE   = 0.5
SEED        = 11
START_FILE  = "start.txt"


def generate_start(filename, n=N_STARS, box=BOX_SIZE,
                   mass_range=MASS_RANGE, vel_scale=VEL_SCALE,
                   G=G_SI, seed=SEED):
    rng = np.random.default_rng(seed)

    # Положения: равномерно в шаре радиуса box/2
    r = (box / 2) * rng.random(n) ** (1.0 / 3.0)
    theta = rng.uniform(0, np.pi, n)
    phi   = rng.uniform(0, 2 * np.pi, n)
    x = r * np.sin(theta) * np.cos(phi)
    y = r * np.sin(theta) * np.sin(phi)
    z = r * np.cos(theta)

    # Массы
    M = rng.uniform(mass_range[0], mass_range[1], n)

    # Вириальная скорость
    M_total = M.sum()
    R_char  = box / 2
    v_char  = np.sqrt(G * M_total / R_char)

    vx = rng.normal(0, v_char * vel_scale, n)
    vy = rng.normal(0, v_char * vel_scale, n)
    vz = rng.normal(0, v_char * vel_scale, n)

    with open(filename, "w") as f:
        f.write(f"{n}\n")
        for i in range(n):
            f.write(f"{x[i]:.10e} {y[i]:.10e} {z[i]:.10e} "
                    f"{vx[i]:.10e} {vy[i]:.10e} {vz[i]:.10e} "
                    f"{M[i]:.10e}\n")

    print(f"[generate] {filename}: n={n}")
    print(f"[generate] box = {box:.3e} м = {box/PARSEC:.2f} пк")
    print(f"[generate] M_total = {M_total:.3e} кг = {M_total/M_SUN:.1f} M_☉")
    print(f"[generate] v_char = {v_char:.3e} м/с = {v_char/1000:.2f} км/с")


if __name__ == "__main__":
    if os.path.exists(START_FILE):
        print(f"[generate] overwriting existing {START_FILE}")
    generate_start(START_FILE)