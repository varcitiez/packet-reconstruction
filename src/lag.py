"""
lag.py -- simulates a bad network at the sender by dropping or delaying packets.

Name: [YOUR NAME]
Collaborators: [NONE / LIST NAMES]
Academic integrity statement: [TODO: paste the ENGR 13300 statement here]

Key components:
    decide_fate(drop_prob, delay_prob, max_delay, rng) -> ("send" | "drop" | "delay", delay_seconds)
"""


def decide_fate(drop_prob, delay_prob, max_delay, rng):
    """
    Decide what happens to one outgoing packet.

    Returns (action, delay_seconds). `rng` is a random.Random instance so a
    seed reproduces the exact same drop pattern for every method.
    """
    if drop_prob < 0 or delay_prob < 0 or drop_prob + delay_prob > 1:
        raise ValueError("drop_prob and delay_prob must be >= 0 and sum to <= 1")
    roll = rng.random()
    if roll < drop_prob:
        return "drop", 0.0
    if roll < drop_prob + delay_prob:
        return "delay", rng.uniform(0.0, max_delay)
    return "send", 0.0
