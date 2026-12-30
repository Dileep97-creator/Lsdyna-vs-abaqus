"""All inputs in one place. Units: mm, tonne, s, N, MPa."""
RHO = 7.85e-9            # paper
E, NU = 210000.0, 0.30
# Johnson-Cook, AISI 1020: J. Eng. Sci. 5(2), 2018 (NOT from the reference paper)
A, B, N, C, EPS0 = 333.0, 737.0, 0.15, 0.008, 1.0
FAIL_STRAIN = 0.8        # plastic strain at element deletion: ASSUMPTION, calibrate

D = 10.0                 # sphere diameter (paper)
BLOCK = 100.0            # target cube edge (paper)
GAP = 0.01
VELOCITIES = (250, 500, 750, 1000)   # m/s (paper)
CELLS = (50, 100, 200)               # paper: uniform cells per target edge
# (cells, velocity) pairs reported in the paper's Table 2
MATRIX = [(n, v) for n in (50, 100) for v in VELOCITIES] + [(200, 1000)]
FRICTION = 0.0           # not stated in the paper
T_END, DT_HIST, DT_FIELD = 60e-6, 2e-7, 2e-6
