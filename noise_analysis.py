"""
noise_analysis.py

Acoustic helpers to convert transverse motion into acoustic pressure and SPL,
and invert SPL decay to compute radius to thresholds.
"""

import numpy as np

def compute_transverse_strain(eps_axial, poisson_ratio):
    """
    eps_axial : ndarray (unitless)
    Returns eps_transverse = -nu * eps_axial
    """
    return -poisson_ratio * eps_axial

def compute_transverse_velocity_from_eps(eps_trans, time_s, perimeter_m):
    """
    v_trans(t) = perimeter * d(eps_trans)/dt  [m/s]

    Uses np.gradient(eps_trans, time_s) for derivative.
    """
    de_dt = np.gradient(eps_trans, time_s)
    v_trans = perimeter_m * de_dt
    return v_trans

def pressure_from_vtrans(v_trans, rho, c):
    """
    p(t) = rho * c * v_trans(t)
    """
    return rho * c * v_trans

def spl_from_pressure(p_time, p_ref):
    """
    Compute SPL (dB) from pressure time-series.

    Uses peak amplitude (recommended for impulse event):
      SPL_peak = 20*log10(p_peak / (p_ref*sqrt(2)))
    Also returns time series SPL for debugging/plotting.
    """
    p_abs = np.abs(p_time)
    p_peak = np.max(p_abs)
    if p_peak <= 0 or not np.isfinite(p_peak):
        return -np.inf, np.full_like(p_time, -np.inf)
    spl_peak = 20.0 * np.log10(p_peak / (p_ref * np.sqrt(2.0)))
    # instantaneous time series (clamped)
    spl_time = 20.0 * np.log10(np.maximum(p_abs, 1e-20) / (p_ref * np.sqrt(2.0)))
    return spl_peak, spl_time

def distance_for_threshold(spl0_db, threshold_db):
    """
    Invert SPL(r) = SPL0 + 10*log10(1/r) to solve for r (meters).
    Assumes SPL0 is referenced at r=1 m.
    r = 10**((SPL0 - threshold)/10)
    """
    r = 10.0 ** ((spl0_db - threshold_db) / 10.0)
    return r

def scale_spl_by_stroke(spl_ref, stroke_ref_m, stroke_m_array):
    """
    Scale a reference SPL linearly by stroke (assumption).
    spl_ref : float (dB) - measured SPL at stroke_ref_m
    stroke_ref_m : float (m)
    stroke_m_array : ndarray of strokes (m) to scale for

    Returns array of SPLs for each stroke in stroke_m_array
    """
    stroke_ref_m = float(stroke_ref_m)
    if stroke_ref_m <= 0 or not np.isfinite(stroke_ref_m):
        raise ValueError("stroke_ref_m must be positive and finite for scaling.")
    ratio = stroke_m_array / stroke_ref_m
    return spl_ref * ratio
