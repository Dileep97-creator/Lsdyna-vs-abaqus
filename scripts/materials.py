"""The four hardening laws of the paper, all derived from one Johnson-Cook curve."""
import config as c

MODELS = ("mat003", "mat018", "mat024", "mat098")
STRAINS = [0.0, 0.002, 0.005, 0.01, 0.02, 0.05, 0.1, 0.2, 0.3, 0.5, 0.8, 1.5]


def jc(ep):
    return c.A + c.B * ep**c.N


def bilinear():
    """MAT_003: yield A, tangent modulus from the secant between ep = 0 and 0.2."""
    ep = 0.2
    h = (jc(ep) - c.A) / ep                       # plastic modulus
    return c.A, h, c.E * h / (c.E + h)            # yield, H, Etan


def power_law():
    """MAT_018: sigma = K * eps_total^n, fitted through ep = 0.02 and 0.2."""
    import math
    e1, e2 = 0.02 + jc(0.02) / c.E, 0.2 + jc(0.2) / c.E
    n = math.log(jc(0.2) / jc(0.02)) / math.log(e2 / e1)
    return jc(0.2) / e2**n, n


def table(model):
    """(true stress, plastic strain) points representing each law."""
    if model == "mat003":
        y, h, _ = bilinear()
        return [(y + h * e, e) for e in STRAINS]
    if model == "mat018":
        k, n = power_law()
        eps_y = (c.E / k) ** (1 / (n - 1))
        return [(k * (eps_y + e) ** n, e) for e in STRAINS]
    return [(jc(e), e) for e in STRAINS]
