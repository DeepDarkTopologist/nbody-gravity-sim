#include "state.h"
#include <fstream>
#include <iostream>

bool readState(const char* filename, State& out) {
    std::ifstream f(filename);
    if (!f) {
        std::cerr << "readState: cannot open " << filename << "\n";
        return false;
    }

    long long n;
    if (!(f >> n)) {
        std::cerr << "readState: cannot read n from " << filename << "\n";
        return false;
    }
    if (n < 0) {
        std::cerr << "readState: negative n = " << n << "\n";
        return false;
    }

    out.x.resize(n);  out.y.resize(n);  out.z.resize(n);
    out.vx.resize(n); out.vy.resize(n); out.vz.resize(n);
    out.M.resize(n);

    for (long long j = 0; j < n; ++j) {
        if (!(f >> out.x[j] >> out.y[j] >> out.z[j]
                >> out.vx[j] >> out.vy[j] >> out.vz[j] >> out.M[j])) {
            std::cerr << "readState: not enough data at line " << j + 2 << "\n";
            return false;
        }
    }
    return true;
}