import numpy as np
from modules.helpers import make_list
from modules.physics import get_pressure_by_transducers_in_point, get_pressure_change_by_transducers_in_point, get_directivity_data
from modules import params


def _build_points(x, z):
    y = np.zeros_like(x, dtype=float)
    return np.stack((x, y, z), axis=0)


def _transducer_arrays(transducers):
    positions = np.array([t.pos for t in transducers], dtype=float)
    norms = np.array([t.norm for t in transducers], dtype=float)
    phase_shifts = np.array([t.phase_shift for t in transducers], dtype=float)
    return positions, norms, phase_shifts

def get_far_field_directivity(x, z, transducer):
    return get_directivity_data(_build_points(x, z), transducer)


def get_pressure_wave(x, z, transducers, phase=0, phase_shift=0, type='complex'):

    transducers = make_list(
        transducers)  # TODO: Hier landen jetzt in der Regel Tupel -> Tupelinhalt muss geändert werden

    if len(transducers) == 0:
        return np.zeros((params.RES, params.RES), dtype=float)

    points = _build_points(x, z)
    positions, norms, phase_shifts = _transducer_arrays(transducers)

    return get_pressure_by_transducers_in_point(points, positions, norms, phase_shifts, phase, type)


def get_interference(x, z, transducers, phase=0, phase_shift=0, type='complex'):
    bottom_wave = get_pressure_wave(x, z, transducers[0], phase, type=type)
    top_wave = get_pressure_wave(x, z, transducers[1], phase, type=type)

    return (bottom_wave + top_wave)


def get_pressure_change(x, z, transducers, phase_shift=0, type="complex"):
    transducers = make_list(transducers)

    if len(transducers) == 0:
        return np.zeros((params.RES, params.RES), dtype=float)

    if isinstance(transducers[0], (list, tuple)):
        all_transducers = list(transducers[0]) + list(transducers[1])
    else:
        all_transducers = list(transducers)

    if len(all_transducers) == 0:
        return np.zeros((params.RES, params.RES), dtype=float)

    points = _build_points(x, z)
    positions, norms, _phase_shifts = _transducer_arrays(all_transducers)

    return get_pressure_change_by_transducers_in_point(points, positions, norms, type)


if __name__ == "__main__":
    pass
