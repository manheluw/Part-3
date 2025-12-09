"""
pile_driving.py

Support functions from Part 2, extended with defensive checks and small fixes.
"""

from pathlib import Path
import numpy as np
import warnings
import matplotlib.pyplot as plt

# Unit constants (used in notebooks too)
FT_TO_M = 0.3048
IN_TO_M = 0.0254
PSI_TO_PA = 6894.757
LB_TO_KG = 0.45359237
G = 32.2  # ft/s^2 (kept for the original h-from-bpm calc)
G_SI = 9.80665  # m/s^2

def import_log_file(log_file):
    """
    Import pile-driving log data from a CSV file.

    Expected format:
      Line 1: Pile ID,<ID>,
      Line 2: Tip elevation (feet),<value>,
      (data begins at line 5) columns: Depth (feet), Energy (BPM), Blows per foot

    Parameters
    ----------
    log_file : str or Path

    Returns
    -------
    pile_id : str
    elevation : ndarray (feet)  -- elevation for each measurement (same length as data)
    bpm : ndarray (blows per minute)
    bpf : ndarray (blows per foot)
    final_tip_elevation : float (feet)
    """
    log_file = Path(log_file)
    with open(log_file, "r") as f:
        line1 = f.readline().strip()
        # tolerate extra commas/spaces
        pile_id = line1.split(",")[1].strip() if "," in line1 else line1.strip()
        line2 = f.readline().strip()
        final_tip_elevation = float(line2.split(",")[1].strip())
    # read data starting at row 5 (skip headers)
    data = np.loadtxt(log_file, delimiter=",", skiprows=4)
    depth = data[:, 0]  # feet
    bpm = data[:, 1]
    bpf = data[:, 2]
    # depth likely increases downward; elevation = tip_elev + (depth_last - depth)
    elevation = final_tip_elevation + depth[-1] - depth
    return pile_id, elevation, bpm, bpf, final_tip_elevation


def bpm_to_stroke(bpm):
    """
    Convert BPM to hammer fall height (stroke) in feet.

    Assumptions:
    - Hammer in free fall between blows.
    - Half the time between blows is spent falling.
    - Uses kinematic equation: h = 0.5 * g * t^2, with g = 32.2 ft/s^2.

    Parameters
    ----------
    bpm : float or ndarray  (blows per minute)

    Returns
    -------
    height : float or ndarray  (feet)
    """
    bpm = np.asarray(bpm, dtype=float)
    # Avoid division by zero and invalid values
    with np.errstate(divide="ignore", invalid="ignore"):
        time_between_blows = 60.0 / bpm  # s per blow
    # half the time is fall time; protect zeros
    fall_time = np.where(np.isfinite(time_between_blows), time_between_blows / 2.0, np.nan)
    height = 0.5 * G * (fall_time ** 2)
    # When bpm is zero or nan, height becomes nan
    height = np.where(np.isfinite(height) & (height >= 0), height, np.nan)
    return height


def s0_pile_capacity(bpf, fall_height, w, a, length, area, mod):
    """
    Calculate pile ultimate capacity using the S0 equation.

    Parameters
    ----------
    bpf : float or ndarray  (blows per foot)
    fall_height : float or ndarray (feet)
    w : float (hammer weight in pounds)
    a : float (hammer efficiency)
    length : float (pile length ft)
    area : float (in^2)
    mod : float (E in psi)

    Returns
    -------
    capacity : float or ndarray (pounds)
    """
    bpf = np.asarray(bpf, dtype=float)
    fall_height = np.asarray(fall_height, dtype=float)
    # pile_set in ft/blow
    with np.errstate(divide="ignore", invalid="ignore"):
        pile_set = 1.0 / bpf
    # S0 term
    s0 = np.sqrt((a * fall_height * w * length) / (2.0 * area * mod))
    # avoid divide by zero when pile_set + s0 == 0
    denom = pile_set + s0
    with np.errstate(divide="ignore", invalid="ignore"):
        capacity = (a * fall_height * w) / denom
    # When denom is zero or invalid -> return nan
    capacity = np.where(np.isfinite(capacity), capacity, np.nan)
    return capacity


def run_analysis(
    log_file,
    hammer_weight=20_000,
    hammer_efficiency=0.4,
    pile_length=150,
    pile_area=477,
    modulus=6_000_000,
    summary=False,
):
    """
    Top-level function: read pile log, compute stroke, estimate capacity.

    Returns:
      pile_id, elevation, bpm, bpf, q (capacity in pounds), final_tip_elevation
    """
    pile_id, elevation, bpm, bpf, final_tip_elevation = import_log_file(log_file)
    height = bpm_to_stroke(bpm)  # feet
    q = s0_pile_capacity(bpf, fall_height=height, w=hammer_weight, a=hammer_efficiency, length=pile_length, area=pile_area, mod=modulus)
    if summary:
        print("\nPile installation summary")
        print("-" * 40)
        print(f"{'Pile ID:':<20} {pile_id:>6}")
        print(f"{'Final tip elevation:':<20} {elevation[-1]:>8.1f} {'feet':>6}")
        # report last capacity in kips
        last_q_kips = (q[-1] / 1000.0) if np.isfinite(q[-1]) else np.nan
        print(f"{'Pile capacity:':<20} {last_q_kips:>6.0f} {'kips':>8}")
        print("-" * 40)
    return pile_id, elevation, bpm, bpf, q, final_tip_elevation


def pile_plot(pile_id, elevation, bpm, bpf, q):
    """
    Create a two-panel plot for BPM/BPF and capacity vs elevation.
    Elevation is on the vertical axis (as required).
    """
    fig, ax = plt.subplots(nrows=1, ncols=2, dpi=200, figsize=(10,6))
    log_ax = ax[0]
    q_ax = ax[1]

    # Plot BPM vs elevation
    log_ax.plot(bpm, elevation, label="BPM", linestyle="-", marker=None)
    log_ax.set_xlabel("Blows per minute (BPM)")
    log_ax.set_ylabel("Elevation (ft)")
    log_ax.invert_yaxis()

    # Top twin axis for BPF
    log_ax_top = log_ax.twiny()
    log_ax_top.plot(bpf, elevation, label="BPF", color="tab:orange")
    log_ax_top.set_xlabel("Blows per foot (BPF)")

    # Capacity plot (kips) on right panel
    q_ax.plot(q / 1000.0, elevation, label=pile_id, color="tab:green")
    q_ax.xaxis.tick_top()
    q_ax.xaxis.set_label_position("top")
    q_ax.set_xlabel("Capacity (kips)")
    q_ax.set_ylabel("Elevation (ft)")
    q_ax.set_xlim(left=0)
    q_ax.invert_yaxis()

    # Legend combined
    lines1, labels1 = log_ax.get_legend_handles_labels()
    lines2, labels2 = log_ax_top.get_legend_handles_labels()
    log_ax.legend(lines1 + lines2, labels1 + labels2, loc="upper right")

    fig.suptitle(f"Pile Analysis: {pile_id}")
    plt.tight_layout()
    plt.show()
