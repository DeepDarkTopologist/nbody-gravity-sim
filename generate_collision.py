#!/usr/bin/env python3
"""
generate_collision.py

Два связанных скопления летят навстречу друг другу.
Генерирует start.txt в СИ (м, м/с, кг).
"""

import numpy as np

# --- СИ-константы ---
G_SI   = 6.67430e-11
PARSEC = 3.0856775814913673e16
M_SUN  = 1.98892e30

# --- параметры сценария ---
N_PER_CLUSTER   = 100          # звёзд в каждом скоплении
R_CLUSTER       = 1.0 * PARSEC # радиус каждого скопления
D_SEPARATION    = 10.0 * PARSEC# расстояние между центрами
V_APPROACH      = 2.0 * 50.0 # скорость сближения (м/с), ~2 * V₀
SEED            = 10
START_FILE      = "start.txt"

# Массы звёзд: диапазон как у Солнца
MASS_RANGE      = (0.5 * M_SUN, 2.0 * M_SUN)


def virial_velocity(M_total, R, G=G_SI):
    """Характерная скорость связанного скопления: sqrt(G·M/R)."""
    return np.sqrt(G * M_total / R)


def generate_cluster(n, center, bulk_velocity, radius, rng,
                     mass_range=MASS_RANGE, vel_scale=0.5):
    """Генерирует одно скопление: шар радиуса radius в центре center,
    с общей скоростью bulk_velocity и внутренними скоростями ~ вириальными."""
    cx, cy, cz = center
    bvx, bvy, bvz = bulk_velocity

    # Положения: равномерно в шаре
    r = radius * rng.random(n) ** (1.0/3.0)
    theta = rng.uniform(0, np.pi, n)
    phi   = rng.uniform(0, 2*np.pi, n)
    x = cx + r * np.sin(theta) * np.cos(phi)
    y = cy + r * np.sin(theta) * np.sin(phi)
    z = cz + r * np.cos(theta)

    # Массы
    M = rng.uniform(mass_range[0], mass_range[1], n)
    M_total = M.sum()

    # Внутренние скорости ~ вириальные, масштабированные
    v_char = virial_velocity(M_total, radius)
    vx = bvx + rng.normal(0, v_char * vel_scale, n)
    vy = bvy + rng.normal(0, v_char * vel_scale, n)
    vz = bvz + rng.normal(0, v_char * vel_scale, n)

    return dict(x=x, y=y, z=z, vx=vx, vy=vy, vz=vz, M=M, n=n)


def main():
    rng = np.random.default_rng(SEED)

    # Два кластера: левый летит вправо, правый — влево
    half = D_SEPARATION / 2
    left  = generate_cluster(
        N_PER_CLUSTER,
        center=(-half, 0.0, 0.0),
        bulk_velocity=(+V_APPROACH, 0.0, 0.0),
        radius=R_CLUSTER,
        rng=rng)
    right = generate_cluster(
        N_PER_CLUSTER,
        center=(+half, 0.0, 0.0),
        bulk_velocity=(-V_APPROACH, 0.0, 0.0),
        radius=R_CLUSTER,
        rng=rng)

    # Собираем всё
    total_n = left["n"] + right["n"]
    with open(START_FILE, "w") as f:
        f.write(f"{total_n}\n")
        for cluster in (left, right):
            for i in range(cluster["n"]):
                f.write(
                    f"{cluster['x'][i]:.10e} {cluster['y'][i]:.10e} {cluster['z'][i]:.10e} "
                    f"{cluster['vx'][i]:.10e} {cluster['vy'][i]:.10e} {cluster['vz'][i]:.10e} "
                    f"{cluster['M'][i]:.10e}\n")

    # Информация
    M_left = left["M"].sum()
    M_right = right["M"].sum()
    v_char_left = virial_velocity(M_left, R_CLUSTER)
    print(f"[generate] {START_FILE}: n={total_n} "
          f"({N_PER_CLUSTER} + {N_PER_CLUSTER})")
    print(f"[generate] R = {R_CLUSTER/PARSEC:.2f} пк, "
          f"d = {D_SEPARATION/PARSEC:.2f} пк")
    print(f"[generate] M_left = {M_left/M_SUN:.1f} M_☉, "
          f"M_right = {M_right/M_SUN:.1f} M_☉")
    print(f"[generate] v_char ≈ {v_char_left:.1f} м/с = "
          f"{v_char_left/1000:.2f} км/с")
    print(f"[generate] v_approach = {V_APPROACH:.1f} м/с = "
          f"{V_APPROACH/1000:.2f} км/с")
    print(f"[generate] время сближения ~ d/(2·v) ≈ "
          f"{(D_SEPARATION/(2*V_APPROACH))/3.15576e7:.0f} лет")


if __name__ == "__main__":
    main()