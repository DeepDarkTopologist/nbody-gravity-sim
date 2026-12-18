#pragma once

#include <vector>

struct State {
    std::vector<double> x;
    std::vector<double> y;
    std::vector<double> z;
    std::vector<double> vx;
    std::vector<double> vy;
    std::vector<double> vz;
    std::vector<double> M;
};

bool readState(const char* filename, State& out);