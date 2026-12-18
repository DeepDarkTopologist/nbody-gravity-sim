#include <iostream>
#include <algorithm>
#include <vector>
#include <cstdlib>
#include <fstream>
#include <cmath>

#include "state.h"
#include "physics.h"
#include "constants.h"
#include "io.h"

double adapdt(State& s) {
    const long long n = s.x.size();
    if (n < 2) return 1.0;

    double minR = 1e300;
    for (long long i = 0; i < n; ++i)
        for (long long j = 0; j < i; ++j)
            minR = std::min(minR, r(s, i, j, 0));

    double V = 0.0;
    for (long long i = 0; i < n; ++i) {
        double v = std::sqrt(s.vx[i]*s.vx[i] + s.vy[i]*s.vy[i] + s.vz[i]*s.vz[i]);
        V = std::max(V, v);
    }
    const double V_MIN = 1.0;
    if (V < V_MIN) V = V_MIN;

    return minR / V;
}

int main() {
    double softening = 1e8;

    State s;
    if (!readState("start.txt", s)) {
        std::cerr << "Failed to read start.txt\n";
        return 1;
    }

    double t_years;
    std::cout << "Simulation time in years: ";
    if (!(std::cin >> t_years) || t_years <= 0) {
        std::cerr << "Invalid simulation time\n";
        return 1;
    }
    const double t = t_years * YEAR;

    bool isadaptive;
    std::cout << "Do you want adaptive dt? 1 - yes, 0 - no: ";
    if (!(std::cin >> isadaptive)) {
        std::cerr << "Invalid choice\n";
        return 1;
    }

    // Прогресс каждый 1%
    int last_percent = -1;
    auto save_and_print = [&](double Dt, double dt_now) {
        int p = (int)(100.0 * Dt / t);
        if (p > last_percent) {
            last_percent = p;
            std::cout << "[" << p << "%] t = " << Dt / YEAR
                      << " years \n";

            if (!appendState("trajectory.txt", s)) {
                std::cerr << "Failed to append to trajectory.txt\n";
            }
        }
    };

    double Dt = 0.0;
    long long steps = 0;

    std::ofstream("trajectory.txt").close();

    if (isadaptive) {
        double par;
        std::cout << "Adaptive dt parameter (5 - bad, 50 - good), min 3: ";
        if (!(std::cin >> par) || par <= 0) {
            std::cerr << "Invalid par\n";
            return 1;
        }
        par = std::max(3.0, static_cast<double>(par));

        save_and_print(0.0, 0.0);
        while (Dt < t) {
            double dt = std::min(adapdt(s) / par, t - Dt);
            step(s, dt, 0.0);
            Dt += dt;
            ++steps;
            save_and_print(Dt, dt);
        }
    } else {
        double dt_years;
        std::cout << "dt in years: ";
        if (!(std::cin >> dt_years) || dt_years <= 0 || dt_years > t_years) {
            std::cerr << "Invalid dt\n";
            return 1;
        }
        const double dt = dt_years * YEAR;

        save_and_print(0.0, 0.0);
        while (Dt < t) {
            double step_dt = std::min(dt, t - Dt);
            step(s, step_dt, softening);
            Dt += step_dt;
            ++steps;
            save_and_print(Dt, step_dt);
        }
    }

    std::cout << "Steps: " << steps << "\n";
    std::cout << "Done. See trajectory.txt\n";

    std::cout << "Running analysis...\n";
    int ret = std::system("python analyze.py");
    if (ret != 0) {
        std::cerr << "analyze.py failed with code " << ret << "\n";
    }

    return 0;
}