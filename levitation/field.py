"""The sound field, added up from the waves of all transducers.

Each transducer counts as a flat piston of radius a. At the distance d and at the angle theta to its direction, its sound
pressure is

    p = D / d * exp(i (k d - phase))    with    D = 2 J1(k a sin theta) / (k a sin theta)

where k = 2 pi / wavelength. The model "complex" uses this formula. The model "simple" leaves out D and 1/d, so only the
differences in path length count.
"""

import numpy as np
from scipy.special import j1

MODELS = ("complex", "simple")


def directivity(sin_theta, ka):
    """Strength of the sound that a flat piston sends in a direction, compared with straight ahead."""
    argument = ka * np.asarray(sin_theta, dtype=float)
    ahead = np.abs(argument) < 1e-9
    return np.where(ahead, 1.0, 2 * j1(argument) / np.where(ahead, 1.0, argument))


def pressure(x, y, z, levitator, transducers=None, model="complex"):
    """Sound pressure at the points x, y, z (metres) as a complex number.

    The absolute value is the strength of the swing, the real part is the pressure at the start of a period. One
    transducer causes the pressure 1 straight ahead at a distance of one metre.
    """
    if model not in MODELS:
        raise ValueError(f"Unknown model {model!r}, choose one of {', '.join(MODELS)}")

    k = levitator.wavenumber
    total = np.zeros(np.broadcast(x, y, z).shape, dtype=complex)
    for transducer in levitator.transducers if transducers is None else transducers:
        dx, dy, dz = (axis - start for axis, start in zip((x, y, z), transducer.position))
        # The formula holds only away from the transducer, so points closer than its radius count as being that far away.
        d = np.maximum(np.sqrt(dx**2 + dy**2 + dz**2), levitator.radius)
        wave = np.exp(1j * (k * d - transducer.phase - np.pi / 2))
        if model == "complex":
            cos_theta = (dx * transducer.direction[0] + dy * transducer.direction[1] + dz * transducer.direction[2]) / d
            wave = wave * directivity(np.sqrt(np.clip(1 - cos_theta**2, 0, 1)), k * levitator.radius) / d
        total += wave
    return total


def at_time(field, phase):
    """Pressure at one moment. The phase runs from 0 to 2 pi within a period."""
    return np.real(field * np.exp(-1j * phase))


def still_points(levitator, steps=8001):
    """Heights on the axis at which the pressure swings least. This is where small objects float."""
    z = np.linspace(0, levitator.height, steps)
    swing = np.abs(pressure(0.0, 0.0, z, levitator))
    lowest = (swing[1:-1] < swing[:-2]) & (swing[1:-1] < swing[2:])
    return z[1:-1][lowest]
