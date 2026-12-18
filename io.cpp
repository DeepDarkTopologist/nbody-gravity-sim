#include "io.h"
#include <iostream>

bool appendState(const char* filename, State& s) {
    std::ofstream f(filename, std::ios::app);
    if (!f) {
        std::cerr << "appendState: cannot open " << filename << "\n";
        return false;
    }
    const long long n = s.x.size();
    f << n << "\n";
    for (long long i = 0; i < n; ++i) {
        f << s.x[i]  << " " << s.y[i]  << " " << s.z[i]  << " "
          << s.vx[i] << " " << s.vy[i] << " " << s.vz[i] << " "
          << s.M[i]  << "\n";
    }
    return true;
}
