"""
Description:
    

Author:
    Gabriel Magwood, gmagwood@purdue.edu

Contributors:
    Name, login@purdue [repeat for each]

    My contributor(s) helped me:
    [ ] understand the assignment expectations without
        telling me how they will approach it.
    [ ] understand different ways to think about a solution
        without helping me plan my solution.
    [ ] think through the meaning of a specific error or
        bug present in my code without looking at my code.
    Note that if you helped somebody else with their code, you
    have to list that person as a contributor here as well.

Academic Integrity Statement:
    I have not used source code obtained from any unauthorized
    source, either modified or unmodified; nor have I provided
    another student access to my code.  The project I am
    submitting is my own original work.
"""

import ipaddress
import random
import time
from pathlib import Path

import pyfiglet
import pyautogui
from src import packets, methods, analysis, network

TOTAL_PACKETS = 5_000
LINE_FIT_POINTS = 5     # how many recent packets the line of best fit uses
CHANNEL_NAMES = ("x", "y")  # mouse position, one value per channel

RESULTS_DIR = Path("results")
SENDER_LOG_PATH = RESULTS_DIR / "sender_log.csv"
RECEIVER_LOG_PATH = RESULTS_DIR / "receiver_log.csv"

# Sender side source of truth
packet_log = []

def get_settings():
    while True:
        rate = input("Choose packet rate (packet/sec) -> ")
        try:
            rate = float(rate)
        except ValueError:
            print("Error! Packet rate must be a number!\n")
            continue

        if rate <= 0:
            print("Error! Packet rate must be positive and nonzero!\n")
        else:
            break

    while True:
        mode = input("Select mode [1-2] (1: Sender 2: Receiver) -> ")
        try:
            mode = int(mode)
        except ValueError:
            print("Error! Mode must be a whole number!\n")
            continue

        if mode not in {1, 2}:
            print("Error! Mode must be 1 or 2!\n")
        else:
            break

    # Only the sender needs these; the receiver listens on every interface
    host = None
    drop_prob = 0.0

    if mode == 1:
        while True:
            host = input("Choose a host (IPv4 address, e.g. 192.168.1.5) -> ").strip()
            try:
                # TODO: TO DOCUMENT USED AI TO FIND THIS LIBRARY
                ipaddress.IPv4Address(host)
            except ipaddress.AddressValueError:
                print("Error! Host must be a valid IPv4 address!\n")
                continue
            break

    while True:
        port = input("Choose a socket port [1024-65535] -> ")
        try:
            port = int(port)
        except ValueError:
            print("Error! Port must be a whole number!\n")
            continue

        if not (1024 <= port <= 65535):
            print("Error! Port must be within [1024-65535]!\n")
        else:
            break

    if mode == 1:
        while True:
            drop_prob = input("Choose drop probability [0-1] -> ")
            try:
                drop_prob = float(drop_prob)
            except ValueError:
                print("Error! Drop probability must be a number!\n")
                continue

            if not (0 <= drop_prob <= 1):
                print("Error! Drop probability must be within [0-1]!\n")
            else:
                break

    return {
        "rate": rate,
        "mode": mode,
        "host": host,
        "port": port,
        "drop_prob": drop_prob
    }


def run_sender(socket, settings):
    """Send packets at settings['rate'] Hz, skipping any that network.should_drop picks."""
    interval = 1 / settings["rate"]
    address = (settings["host"], settings["port"])
    rng = random.Random()
    dropped = 0
    start = time.monotonic()
    next_send_time = start
    seq = 1

    print(f"Sending {TOTAL_PACKETS} packets to {settings['host']}:{settings['port']}... (Ctrl+C to stop)")

    try:
        while seq <= TOTAL_PACKETS:
            timestamp = time.monotonic() - start
            (x, y) = pyautogui.position()
            is_dropped = network.should_drop(settings["drop_prob"], rng)

            # Record a sender-side log, including dropped packets (the ground truth)
            packet_log.append((seq, timestamp, (x, y), is_dropped))

            # Simulate a lossy network by never sending the dropped packet
            if is_dropped:
                dropped += 1
            else:
                raw_packet = packets.package_packet(seq, timestamp, (x, y))
                network.send_packet(socket, raw_packet, address)

            print(f"\rSent #{seq} ({dropped} dropped)", end="", flush=True)
            seq += 1
            next_send_time += interval

            # Sleep only for whatever is left of this interval, so time spent
            # reading the mouse and sending doesn't slow the rate down
            time_left = next_send_time - time.monotonic()
            if time_left > 0:
                time.sleep(time_left)
    except KeyboardInterrupt:
        print("\nStopped early.")

    print(f"\nDone: {len(packet_log)} packets logged, {dropped} dropped.")

def recent_channel_points(history, channel):
    points = []
    for timestamp, values in history[-LINE_FIT_POINTS:]:
        points.append((timestamp, values[channel]))
    return points

# Estimate packets from first_missing to new_seq
def reconstruct_gap(history, new_point, first_missing, new_seq):
    """
    Estimate every packet from first_missing up to (not including) new_seq.

    history is a list of (timestamp, values) for real packets, and new_point is
    the (timestamp, values) that arrived after the gap.
    Returns {seq: {method name: [one estimate per channel]}}.
    """
    last_time = history[-1][0]
    last_seq = first_missing - 1
    new_time, new_values = new_point

    # Assume the missing packets were spaced evenly between the two real ones
    step = (new_time - last_time) / (new_seq - last_seq)
    estimates = {}

    for seq in range(first_missing, new_seq):
        target_time = last_time + (seq - last_seq) * step
        guess = {"line": [], "interpolation": [], "duplicate": []}

        # The methods work on one channel at a time (mouse x, then mouse y)
        for channel in range(len(new_values)):
            points = recent_channel_points(history, channel)
            after = (new_time, new_values[channel])

            line = methods.extrapolate_line(points, target_time, LINE_FIT_POINTS)
            interpolation = methods.interpolate_between(points[-1], after, target_time)
            duplicate = methods.duplicate_last(points)

            guess["line"].append(line)
            guess["interpolation"].append(interpolation)
            guess["duplicate"].append(duplicate)

        estimates[seq] = guess

    return estimates


def live_estimate(history, rate):
    last_time, last_values = history[-1]
    target_time = last_time + 1 / rate

    estimate = []
    for channel in range(len(last_values)):
        points = recent_channel_points(history, channel)
        guess = methods.extrapolate_line(points, target_time, LINE_FIT_POINTS)
        estimate.append(round(guess, 1))
    return estimate


def run_receiver(socket, settings):
    history = []            # (timestamp, values) of packets that really arrived
    received = {}           # seq -> (timestamp, values), same packets keyed by seq
    reconstructions = {}    # seq -> estimates for each missing packet
    expected_seq = 1
    last_arrival = None
    live_seq = None         # seq that already got a live estimate printed

    # Stop once the sender has been silent for 5 packets' worth of time,
    # but always wait at least 2 seconds
    quiet_limit = 5 / settings["rate"]
    if quiet_limit < 2:
        quiet_limit = 2

    print(f"Listening on port {settings['port']}... (Ctrl+C to stop)")

    try:
        while expected_seq <= TOTAL_PACKETS:
            raw_packet = network.receive_packet(socket)

            if not raw_packet:
                if not last_arrival:
                    continue                    # sender has not started yet
                if time.monotonic() - last_arrival > quiet_limit:
                    break                       # sender is finished

                # The next packet is late. Print one estimate per missing seq
                # so repeated timeouts don't flood the output
                if history and live_seq != expected_seq:
                    estimate = live_estimate(history, settings["rate"])
                    print(f"Packet #{expected_seq} late, live estimate: {estimate}")
                    live_seq = expected_seq
                continue

            packet = packets.unpackage_packet(raw_packet)
            if not packet:
                continue                        # malformed, already reported

            seq, timestamp, _, values = packet
            last_arrival = time.monotonic()
            if seq < expected_seq:
                continue                        # old or repeated packet

            # A jump in seq means packets were lost: fill in the gap
            if seq > expected_seq and history:
                new_point = (timestamp, values)
                gap = reconstruct_gap(history, new_point, expected_seq, seq)
                reconstructions.update(gap)
                print(f"Reconstructed {len(gap)} packet(s) before #{seq}")

            history.append((timestamp, values))
            received[seq] = (timestamp, values)
            expected_seq = seq + 1
    except KeyboardInterrupt:
        print("\nStopped early.")

    print(f"Done: {len(received)} received, {len(reconstructions)} reconstructed.")
    return received, reconstructions


def score_against_sender(reconstructions):
    """Ask for the sender's log (copied from the other device) and print each method's average error."""
    path = input("Path to the sender's log to score methods (Enter to skip) -> ").strip()
    if not path:
        return

    try:
        sender_log = analysis.load_sender_log(path, CHANNEL_NAMES)
    except:
        print("Error! Could not read the sender log")
        return

    scores = analysis.compare_run(sender_log, reconstructions, CHANNEL_NAMES, RESULTS_DIR)
    if not scores:
        print("Nothing to score: no reconstructed packets match the sender log.")
        return

    print("\nAverage distance from the true position (lower is better):")
    best = None
    for method, error in scores.items():
        print(f"  {method}: {error:.1f} pixels")
        if best is None or error < scores[best]:
            best = method
    print(f"Best: {best}\n")

    print(f"Plots saved to {RESULTS_DIR}/")


def sender_mode(settings):
    socket = network.make_sender_socket()
    try:
        run_sender(socket, settings)
    finally:
        socket.close()

    analysis.save_sender_log(SENDER_LOG_PATH, packet_log, CHANNEL_NAMES)
    print(f"Packet source of truth saved to {SENDER_LOG_PATH}")


def receiver_mode(settings):
    # Wait 1.5 intervals before calling a packet late
    timeout = 1.5 / settings["rate"]
    try:
        socket = network.make_receiver_socket("0.0.0.0", settings["port"], timeout)
    except OSError as error:
        print(f"Error! {error}")
        return

    try:
        received, reconstructions = run_receiver(socket, settings)
    finally:
        socket.close()

    analysis.save_receiver_log(RECEIVER_LOG_PATH, received, reconstructions, CHANNEL_NAMES)
    print(f"Receiver log saved to {RECEIVER_LOG_PATH}")
    score_against_sender(reconstructions)


def main():
    banner = pyfiglet.figlet_format("PACKET RECONSTRUCTION")
    print(banner)
    print("-" * 80)

    settings = get_settings()
    RESULTS_DIR.mkdir(exist_ok=True)

    if settings["mode"] == 1:
        sender_mode(settings)
    else:
        receiver_mode(settings)


if __name__ == "__main__":
    main()
