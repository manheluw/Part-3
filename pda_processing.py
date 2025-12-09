"""
pda_processing.py

Reads PDA time-series CSVs (force in kips, time in ms; velocity in ft/s, time in ms),
aligns series, computes axial strain from force given pile geometry and modulus.
"""

from pathlib import Path
import numpy as np
import warnings

# conversions
MS_TO_S = 1e-3
FT_TO_M = 0.3048
KIP_TO_N = 1000.0 * 4.4482216152605  # 1 kip -> N
IN_TO_M = 0.0254
PSI_TO_PA = 6894.757

def read_force_csv(filepath):
    """
    Reads CSV of format: time (ms), force (kips)
    Returns time_s (s), force_N (N)
    """
    data = np.loadtxt(filepath, delimiter=",", skiprows=1)
    time_ms = data[:, 0]
    force_kips = data[:, 1]
    time_s = time_ms * MS_TO_S
    force_N = force_kips * KIP_TO_N
    return time_s, force_N

def read_velocity_csv(filepath):
    """
    Reads CSV of format: time (ms), velocity (ft/s)
    Returns time_s (s), vel_m_s (m/s)
    """
    data = np.loadtxt(filepath, delimiter=",", skiprows=1)
    time_ms = data[:, 0]
    vel_ft_s = data[:, 1]
    time_s = time_ms * MS_TO_S
    vel_m_s = vel_ft_s * FT_TO_M
    return time_s, vel_m_s

def align_time_series(primary_t, arrays_times_values):
    """
    Interpolate arrays_times_values into primary_t.

    primary_t : ndarray - time vector to align to
    arrays_times_values : list of tuples [(t1, v1), (t2, v2), ...]

    Returns list of aligned value arrays corresponding to primary_t
    """
    aligned = []
    for t, v in arrays_times_values:
        # Valid range for interpolation
        t_min = max(min(primary_t), min(t))
        t_max = min(max(primary_t), max(t))
        # restrict primary_t to overlap region to avoid extrapolation
        mask = (primary_t >= t_min) & (primary_t <= t_max)
        if not np.any(mask):
            warnings.warn("No overlap between time series; interpolation will extrapolate.")
            aligned_vals = np.interp(primary_t, t, v)
        else:
            aligned_vals = np.interp(primary_t, t, v)
        aligned.append(aligned_vals)
    return aligned

def compute_strain_from_force(force_N, area_m2, E_pa):
    """
    Compute axial strain from force: eps = (force / area) / E
    Returns unitless strain array.
    """
    stress = force_N / area_m2
    eps = stress / E_pa
    return eps
