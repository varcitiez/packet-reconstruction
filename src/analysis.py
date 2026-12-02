"""
analysis.py -- compares reconstructed data to the sender's ground truth.

Name: [YOUR NAME]
Collaborators: [NONE / LIST NAMES]
Academic integrity statement: [TODO: paste the ENGR 13300 statement here]

Key components:
    rmse(truth, estimate)                 -> float
    score_methods(truth, reconstructions) -> dict of method name -> RMSE
    plot_results(times, truth, reconstructions, path) -> saves a figure
"""


import numpy as np


def rmse(truth, estimate):
    """Root-mean-square error between two equal-length sequences."""
    diff = np.asarray(truth, dtype=float) - np.asarray(estimate, dtype=float)
    return float(np.sqrt(np.mean(diff ** 2)))


def score_methods(truth, reconstructions):
    """`reconstructions` maps method name -> list of estimates at the missing points."""
    return {name: rmse(truth, est) for name, est in reconstructions.items()}


def plot_results(times, truth, reconstructions, path):
    """Overlay truth and each method's reconstruction, then save to `path`."""
    import matplotlib
    matplotlib.use("Agg")  # save to file; no window needed
    import matplotlib.pyplot as plt

    fig, ax = plt.subplots(figsize=(10, 4))
    ax.plot(times, truth, "k-", linewidth=2, label="ground truth")
    for name, est in reconstructions.items():
        ax.plot(times, est, "o--", markersize=4, label=name)
    ax.set_xlabel("time (s)")
    ax.set_ylabel("value")
    ax.legend()
    fig.tight_layout()
    fig.savefig(path, dpi=150)
    plt.close(fig)
