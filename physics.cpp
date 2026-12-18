#include "physics.h"
#include "constants.h"
#include <cmath>

double r(State& s, long long i, long long j, double softening) {
    double dx = s.x[i] - s.x[j];
    double dy = s.y[i] - s.y[j];
    double dz = s.z[i] - s.z[j];
    return std::sqrt(dx*dx + dy*dy + dz*dz + softening*softening);
}

void step(State& s, double dt, double softening) {
    const long long n = s.x.size();
    if (n < 2) return;

    // 1. drift полшага
    for (long long i = 0; i < n; ++i) {
        s.x[i] += 0.5 * dt * s.vx[i];
        s.y[i] += 0.5 * dt * s.vy[i];
        s.z[i] += 0.5 * dt * s.vz[i];
    }

    // 2. kick: силы по новым q
    for (long long i = 0; i < n; ++i) {
        for (long long j = 0; j < i; ++j) {
            double R = r(s, i, j, softening);
            double F = G * s.M[i] * s.M[j] / (R * R);
            s.vx[i] -= dt * F / s.M[i] * (s.x[i] - s.x[j]) / R;
            s.vy[i] -= dt * F / s.M[i] * (s.y[i] - s.y[j]) / R;
            s.vz[i] -= dt * F / s.M[i] * (s.z[i] - s.z[j]) / R;
            s.vx[j] += dt * F / s.M[j] * (s.x[i] - s.x[j]) / R;
            s.vy[j] += dt * F / s.M[j] * (s.y[i] - s.y[j]) / R;
            s.vz[j] += dt * F / s.M[j] * (s.z[i] - s.z[j]) / R;
        }
    }

    // 3. drift полшага
    for (long long i = 0; i < n; ++i) {
        s.x[i] += 0.5 * dt * s.vx[i];
        s.y[i] += 0.5 * dt * s.vy[i];
        s.z[i] += 0.5 * dt * s.vz[i];
    }
}