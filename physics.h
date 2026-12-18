#pragma once

#include "state.h"

void step(State& s, double dt, double softening);

double r(State& s, long long i, long long j, double softening);