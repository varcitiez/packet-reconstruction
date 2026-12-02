"""
methods.py -- the three ways of reconstructing a missing packet's value.

Name: [YOUR NAME]
Collaborators: [NONE / LIST NAMES]
Academic integrity statement: [TODO: paste the ENGR 13300 statement here]

Key components:
    duplicate_last(history)                     -> method 3
    extrapolate_line(history, target_time, n)   -> method 1 (causal)
    interpolate_between(before, after, target_time) -> method 2 (needs the next packet)

`history` is a list of (timestamp, value) pairs for packets that DID arrive,
oldest first. Each function handles a single value channel.
"""


import numpy as np


def duplicate_last(history):
    """Method 3: repeat the most recent received value."""
    return history[-1][1]


def extrapolate_line(history, target_time, n):
    """
    Method 1: least-squares line through the last n received points,
    evaluated at target_time. Falls back to duplicate_last if fewer than
    2 points are available.
    """
    recent = history[-n:]
    if len(recent) < 2:
        return duplicate_last(history)
    times = np.array([t for t, _ in recent])
    values = np.array([v for _, v in recent])
    slope, intercept = np.polyfit(times, values, 1)
    return float(slope * target_time + intercept)


def interpolate_between(before, after, target_time):
    """
    Method 2: straight line between the (timestamp, value) pairs received
    just before and just after the gap, evaluated at target_time.
    Works for any gap length because it only uses the two bracketing points.
    """
    (t0, v0), (t1, v1) = before, after
    return float(np.interp(target_time, [t0, t1], [v0, v1]))
