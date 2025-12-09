"""
plots.py

Small plotting helpers for the notebook.
"""

import matplotlib.pyplot as plt
import numpy as np

def plot_pile_log_and_capacity(pile_id, elevation, bpm, bpf, q):
    fig, ax = plt.subplots(nrows=1, ncols=2, dpi=150, figsize=(10,6))
    log_ax = ax[0]
    q_ax = ax[1]

    log_ax.plot(bpm, elevation, label="BPM", marker=None)
    log_ax.set_xlabel("Blows per minute (BPM)")
    log_ax.set_ylabel("Elevation (ft)")
    log_ax.invert_yaxis()

    log_ax_top = log_ax.twiny()
    log_ax_top.plot(bpf, elevation, label="BPF", color="tab:orange")
    log_ax_top.set_xlabel("Blows per foot (BPF)")

    q_ax.plot(q / 1000.0, elevation, label=f"{pile_id} capacity (kips)", color="tab:green")
    q_ax.xaxis.tick_top()
    q_ax.xaxis.set_label_position("top")
    q_ax.set_xlabel("Capacity (kips)")
    q_ax.set_ylabel("Elevation (ft)")
    q_ax.invert_yaxis()

    lines1, labels1 = log_ax.get_legend_handles_labels()
    lines2, labels2 = log_ax_top.get_legend_handles_labels()
    log_ax.legend(lines1 + lines2, labels1 + labels2, loc="upper right")

    fig.suptitle(f"Pile Analysis: {pile_id}")
    plt.tight_layout()
    return fig

def plot_spl_vs_distance(spl0_db, medium_name, thresholds, max_r=2000.0):
    """
    Plot SPL vs distance on log-x axis using SPL0 at r=1 m.
    thresholds : dict{name: dB}
    """
    r = np.logspace(-1, np.log10(max_r), 400)
    spl_r = spl0_db + 10.0 * np.log10(1.0 / r)
    fig, ax = plt.subplots(dpi=150)
    ax.semilogx(r, spl_r, label=f"SPL ({medium_name})")
    for name, thr in thresholds.items():
        ax.hlines(thr, r[0], r[-1], linestyles="--", label=f"{name} {thr} dB")
    ax.set_xlabel("Distance (m)")
    ax.set_ylabel("SPL (dB)")
    ax.set_title(f"SPL vs distance ({medium_name})")
    ax.grid(True, which="both", ls=":")
    ax.legend()
    return fig

def plot_distance_vs_elevation(elevation, distances_by_threshold):
    """
    distances_by_threshold: dict {threshold_name: ndarray (m) same length as elevation}
    Elevation should be in feet (as in pile logs).
    """
    fig, ax = plt.subplots(dpi=150, figsize=(6,8))
    for name, dist in distances_by_threshold.items():
        ax.plot(dist, elevation, label=name)
    ax.set_xlabel("Distance to threshold (m)")
    ax.set_ylabel("Elevation (ft)")
    ax.set_title("Distance to environmental thresholds vs Elevation")
    ax.legend()
    ax.grid(True)
    ax.invert_yaxis()
    return fig
