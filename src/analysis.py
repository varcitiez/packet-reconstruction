import csv
from pathlib import Path

import matplotlib
import numpy as np
import matplotlib.pyplot as plt

METHOD_NAMES = ("line", "interpolation", "duplicate")

# Average distances
def average_distance(truth, estimate):
    truth = np.array(truth, dtype=float)
    estimate = np.array(estimate, dtype=float)

    distances = np.linalg.norm(truth - estimate, axis=1)
    return float(np.mean(distances))


def score_methods(truth, reconstructions):
    scores = {}
    for method, estimates in reconstructions.items():
        scores[method] = average_distance(truth, estimates)
    return scores


# Stack source of truth graph and each metho'd reconstruction
def plot_results(times, truth, reconstructions, path):
    matplotlib.use("Agg")  # save to file; no window needed

    fig, ax = plt.subplots(figsize=(10, 4))
    ax.plot(times, truth, "k-", linewidth=2, label="source of truth")
    for name, est in reconstructions.items():
        ax.plot(times, est, "o--", markersize=4, label=name)
    ax.set_xlabel("time (s)")
    ax.set_ylabel("value")
    ax.legend()
    fig.tight_layout()
    fig.savefig(path, dpi=150)
    plt.close(fig)

def save_sender_log(path, packet_log, channel_names):
    with open(path, "w", newline="") as file:
        writer = csv.writer(file)
        header = ["seq", "timestamp", "dropped"] + list(channel_names)
        writer.writerow(header)

        for seq, timestamp, values, dropped in packet_log:
            row = [seq, timestamp, int(dropped)] + list(values)
            writer.writerow(row)


def load_sender_log(path, channel_names):
    log = {}
    with open(path, newline="") as file:
        for row in csv.DictReader(file):
            seq = int(row["seq"])
            timestamp = float(row["timestamp"])

            values = []
            for name in channel_names:
                values.append(float(row[name]))

            log[seq] = (timestamp, values)
    return log


def save_receiver_log(path, received, reconstructions, channel_names):
    # e.g. line_x, line_y, interpolation_x, interpolation_y, ...
    method_columns = []
    for method in METHOD_NAMES:
        for channel in channel_names:
            method_columns.append(f"{method}_{channel}")

    # Empty cells for whichever half of the row doesn't apply
    blank_channels = [""] * len(channel_names)
    blank_methods = [""] * len(method_columns)

    # Received and reconstructed seqs never overlap, so together they are
    # every packet from the run in one gap-free sequence
    all_seqs = list(received) + list(reconstructions)
    all_seqs.sort()

    with open(path, "w", newline="") as file:
        writer = csv.writer(file)
        header = ["seq", "status", "timestamp"] + list(channel_names) + method_columns
        writer.writerow(header)

        for seq in all_seqs:
            if seq in received:
                timestamp, values = received[seq]
                row = [seq, "received", timestamp] + list(values) + blank_methods
                writer.writerow(row)
                continue

            # Flatten in the same order as method_columns
            guess = reconstructions[seq]
            estimates = []
            for method in METHOD_NAMES:
                estimates.extend(guess[method])

            row = [seq, "reconstructed", ""] + blank_channels + estimates
            writer.writerow(row)


def compare_run(sender_log, reconstructions, channel_names, out_dir):
    # Only score packets the sender actually logged (it may have been
    # stopped early with Ctrl+C)
    seqs = []
    for seq in sorted(reconstructions):
        if seq in sender_log:
            seqs.append(seq)
    if not seqs:
        return {}

    times = []
    truth = []
    estimates = {"line": [], "interpolation": [], "duplicate": []}

    for seq in seqs:
        timestamp, true_values = sender_log[seq]
        times.append(timestamp)
        truth.append(true_values)

        for method in METHOD_NAMES:
            estimates[method].append(reconstructions[seq][method])

    # Plots show one channel at a time
    for channel, name in enumerate(channel_names):
        channel_truth = [values[channel] for values in truth]
        channel_estimates = {}
        for method in METHOD_NAMES:
            channel_estimates[method] = [values[channel] for values in estimates[method]]

        plot_path = Path(out_dir) / f"plot_{name}.png"
        plot_results(times, channel_truth, channel_estimates, plot_path)

    return score_methods(truth, estimates)
