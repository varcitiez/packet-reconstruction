import numpy as np

# Repeat the most recent received value
def duplicate_last(history):
    return history[-1][1]

# Linear regression based on last n points
def extrapolate_line(history, target_time, n):
    recent = history[-n:]
    if len(recent) < 2:
        return duplicate_last(history)
    times = np.array([t for t, _ in recent])
    values = np.array([v for _, v in recent])
    slope, intercept = np.polyfit(times, values, 1)
    return float(slope * target_time + intercept)


# Interpolating between two points
def interpolate_between(before, after, target_time):
    (t0, v0), (t1, v1) = before, after
    return float(np.interp(target_time, [t0, t1], [v0, v1]))
