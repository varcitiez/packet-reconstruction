# packet-reconstruction

A sender streams its mouse position to a receiver over UDP, which doesn't resend lost packets. The sender can deliberately drop packets to simulate a poor network, and the receiver estimates what each missing packet should have held so the data stays continuous. The goal is to find which of three estimation methods is the most accurate.

Originally built as an individual project for ENGR 13300 at Purdue University.

## Estimation methods

1. **Line of best fit** (`line`): fits a line through the last 5 received points and extrapolates to the missing packet's time.
2. **Linear interpolation** (`interpolation`): interpolates between the packets received before and after the gap. It has to wait for the next packet to arrive, so it can't be used live.
3. **Duplication** (`duplicate`): repeats the last received packet.

When a packet is late, the receiver also prints a live estimate using the line of best fit.

## Results

One run of 5,000 packets at about 50 packets/sec, with 983 packets dropped. The 981 reconstructed packets were scored by their average distance from the true mouse position:

| Method | Average error (pixels) |
| --- | --- |
| Linear interpolation | 5.8 |
| Duplication | 24.4 |
| Line of best fit | 27.5 |

Interpolation was the most accurate. The line of best fit tends to overshoot when the mouse changes direction suddenly.

![Mouse x position and each method's estimates over time](results/plot_x.png)
![Mouse y position and each method's estimates over time](results/plot_y.png)

## Setup

Developed with Python 3.14.

```bash
python3 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
```

## Usage

Run the program on both devices, starting the receiver first. To try it on one computer, use two terminals and `127.0.0.1` as the host.

```bash
python main.py
```

The program asks for:

| Setting | Asked on | Notes |
| --- | --- | --- |
| Packet rate | both | packets/sec, use the same value on both |
| Mode | both | `1` for sender, `2` for receiver |
| Host | sender | the receiver's IPv4 address |
| Port | both | 1024-65535, use the same value on both |
| Drop probability | sender | 0 to 1, e.g. `0.2` drops about 20% of packets |

The sender stops after 5,000 packets, or earlier with Ctrl+C. The receiver then asks for the path to the sender's log so it can score each method. With two devices, copy `results/sender_log.csv` over from the sender first.

Each run overwrites the files in `results/`:

- `sender_log.csv`: every packet, including the dropped ones (the source of truth)
- `receiver_log.csv`: received packets, plus each method's estimate for the missing ones
- `plot_x.png`, `plot_y.png`: estimates compared with the source of truth

## Packet format

Packets are packed in network byte order:

| Field | Type |
| --- | --- |
| Sequence number | unsigned 32-bit int |
| Timestamp (seconds) | 64-bit float |
| Value count | unsigned 8-bit int |
| Values | 64-bit float each |

## Project structure

- `main.py`: settings prompts, sender loop and receiver loop
- `src/packets.py`: packs and unpacks the binary packet format
- `src/network.py`: UDP sockets and simulated packet drops
- `src/methods.py`: the three estimation methods
- `src/analysis.py`: CSV logs, scoring and plots
