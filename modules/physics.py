import numpy as np
import scipy.special as sp

import modules.transducer
from modules.helpers import get_distance_to_transducer, get_angle_to_transducer_normal
from modules.params import TRANSDUCER_RADIUS, BASE_AMP, K


def far_field_directivity(theta, k=K, a=TRANSDUCER_RADIUS):
    temp = k * a * np.sin(theta)
    temp_safe = np.where(np.isclose(temp, 0.0), 1.0, temp)
    directivity = (2 * sp.j1(temp)) / temp_safe
    return np.where(np.isclose(temp, 0.0), 1.0, directivity)


get_far_field_directivity = far_field_directivity


def get_pressure_by_transducers_in_point(p, transducer_positions, transducer_norms, transducer_phase_shifts, phase, type):
    points = np.asarray(p, dtype=float)
    reshape_dims = (transducer_positions.shape[0], 3) + (1,) * (points.ndim - 1)

    vector_tp = points[np.newaxis, ...] - transducer_positions.reshape(reshape_dims)
    d = np.sqrt(np.sum(vector_tp * vector_tp, axis=1))

    phase_total = phase + transducer_phase_shifts.reshape((transducer_phase_shifts.shape[0],) + (1,) * (points.ndim - 1))

    if type == 'complex':
        dot_product = np.sum(transducer_norms.reshape(reshape_dims) * vector_tp, axis=1)
        norm_n = np.linalg.norm(transducer_norms, axis=1).reshape((transducer_norms.shape[0],) + (1,) * (points.ndim - 1))
        d_safe = np.where(np.isclose(d, 0.0), np.finfo(float).eps, d)
        cos_theta = np.clip(dot_product / (norm_n * d_safe), -1.0, 1.0)
        theta = np.arccos(cos_theta)

        far_field_directivity = get_far_field_directivity(theta, K, TRANSDUCER_RADIUS)
        pressure = BASE_AMP * far_field_directivity / d_safe * np.exp(1j * (-(phase_total + (np.pi / 2)) + K * d_safe)).real
        return np.sum(np.nan_to_num(pressure, nan=0.0, posinf=0.0, neginf=0.0), axis=0)

    if type == 'simple':
        pressure = BASE_AMP * np.sin(-phase_total + K * d)
        return np.sum(pressure, axis=0)

    raise ValueError(f"Unsupported value \"{type}\" for parameter \"type\"")


def get_pressure_by_transducer_in_point(p, transducer, phase, type):
    d = get_distance_to_transducer(p, transducer)
    phase += transducer.phase_shift
    if type == 'complex':
        theta = get_angle_to_transducer_normal(p, transducer)
        far_field_directivity = get_far_field_directivity(theta, K, TRANSDUCER_RADIUS)
        d_safe = np.where(np.isclose(d, 0.0), np.finfo(float).eps, d)
        value = BASE_AMP * far_field_directivity / d_safe * np.exp(1j * (-(phase+(np.pi/2)) + K * d_safe)).real
        return np.nan_to_num(value, nan=0.0, posinf=0.0, neginf=0.0)
    elif type == 'simple':
        return BASE_AMP * np.sin(-phase + K * d)
    else:
        raise ValueError(f"Unsupported value \"{type}\" for parameter \"type\"")

def get_directivity_data(p, transducer):
    d = get_distance_to_transducer(p, transducer)
    theta = get_angle_to_transducer_normal(p, transducer)
    far_field_directivity = get_far_field_directivity(theta, K, TRANSDUCER_RADIUS)
    return far_field_directivity


def pressure_change_by_transducer_in_point(t, d, k):
    return k * np.exp(1j * (-(t+(np.pi/2)) + K * d))


def get_pressure_change_by_transducer_in_point(p, transducer, type):
    d = get_distance_to_transducer(p, transducer)
    if type == 'complex':


        theta = get_angle_to_transducer_normal(p, transducer)
        far_field_directivity = get_far_field_directivity(theta, K, TRANSDUCER_RADIUS)



        d_safe = np.where(np.isclose(d, 0.0), np.finfo(float).eps, d)
        k = BASE_AMP * far_field_directivity / d_safe
        return 4 * np.abs(k * np.sin(K * d_safe))
    elif type == 'simple':
        return 4 * np.abs(np.cos(K * d))
    else:
        raise ValueError(f"Unsupported value \"{type}\" for parameter \"type\"")


def get_pressure_change_by_transducers_in_point(p, transducer_positions, transducer_norms, type):
    points = np.asarray(p, dtype=float)
    reshape_dims = (transducer_positions.shape[0], 3) + (1,) * (points.ndim - 1)

    vector_tp = points[np.newaxis, ...] - transducer_positions.reshape(reshape_dims)
    d = np.sqrt(np.sum(vector_tp * vector_tp, axis=1))

    if type == 'complex':
        dot_product = np.sum(transducer_norms.reshape(reshape_dims) * vector_tp, axis=1)
        norm_n = np.linalg.norm(transducer_norms, axis=1).reshape((transducer_norms.shape[0],) + (1,) * (points.ndim - 1))
        d_safe = np.where(np.isclose(d, 0.0), np.finfo(float).eps, d)
        cos_theta = np.clip(dot_product / (norm_n * d_safe), -1.0, 1.0)
        theta = np.arccos(cos_theta)

        far_field_directivity = get_far_field_directivity(theta, K, TRANSDUCER_RADIUS)
        k = BASE_AMP * far_field_directivity / d_safe
        delta = 4 * np.abs(k * np.sin(K * d_safe))
        return np.sum(np.nan_to_num(delta, nan=0.0, posinf=0.0, neginf=0.0), axis=0)

    if type == 'simple':
        return np.sum(4 * np.abs(np.cos(K * d)), axis=0)

    raise ValueError(f"Unsupported value \"{type}\" for parameter \"type\"")

if __name__ == "__main__":
    pass