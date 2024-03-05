import numpy as np


def get_distance_to_transducer(p, transducer):
    p_arr = np.asarray(p, dtype=float)

    if p_arr.ndim == 1:
        vector_tp = p_arr - transducer.pos
    else:
        reshape_dims = (3,) + (1,) * (p_arr.ndim - 1)
        vector_tp = p_arr - transducer.pos.reshape(reshape_dims)

    return np.sqrt(np.sum(vector_tp * vector_tp, axis=0))


def get_angle_to_transducer_normal(vector_0P, transducer):
    vector_0p_arr = np.asarray(vector_0P, dtype=float)

    if vector_0p_arr.ndim == 1:
        vector_tp = vector_0p_arr - transducer.pos
        dot_product = np.dot(transducer.norm, vector_tp)
        norm_tp = np.linalg.norm(vector_tp)
    else:
        reshape_dims = (3,) + (1,) * (vector_0p_arr.ndim - 1)
        vector_tp = vector_0p_arr - transducer.pos.reshape(reshape_dims)
        norm_reshaped = transducer.norm.reshape(reshape_dims)
        dot_product = np.sum(norm_reshaped * vector_tp, axis=0)
        norm_tp = np.sqrt(np.sum(vector_tp * vector_tp, axis=0))

    norm_n = np.linalg.norm(transducer.norm)
    denominator = norm_n * norm_tp
    denominator_safe = np.where(np.isclose(denominator, 0.0), np.finfo(float).eps, denominator)
    cos_theta = np.clip(dot_product / denominator_safe, -1.0, 1.0)

    return np.arccos(cos_theta)


def make_list(input):
    if isinstance(input, (list, tuple)):
        return input

    if hasattr(input, "pos") and hasattr(input, "norm") and hasattr(input, "phase_shift"):
        return [input]

    return input
