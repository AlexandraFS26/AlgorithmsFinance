from random import Random
from statistics import NormalDist
from math import exp, log, sqrt

def normal_draws(m, seed):
    raise NotImplementedError

def grid_draws(m):
    raise NotImplementedError

def black_scholes_call(S0, K, r, sigma, T):
    raise NotImplementedError

def price_call_mc_sums(S0, K, r, sigma, T, draws):
    raise NotImplementedError

def price_call_mc_welford(S0, K, r, sigma, T, draws):
    raise NotImplementedError