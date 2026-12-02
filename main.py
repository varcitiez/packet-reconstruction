
import ipaddress

from src import packets, methods, lag, analysis
import pyfiglet

def get_settings():
    while True:
        rate = input("Choose packet rate -> ")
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
        mode = input("Select mode [1-3] (1: Sender 2: Receiver 3: Local) -> ")
        try:
            mode = int(mode)
        except ValueError:
            print("Error! Mode must be a whole number!\n")
            continue

        if mode not in {1, 2, 3}:
            print("Error! Mode must be 1, 2 or 3!\n")
        else:
            break

    host = "127.0.0.1"
    port = 5005
    if mode in {1, 2}:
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

    return {
        "rate": rate,
        "mode": mode,
        "host": host,
        "port": port
    }


def run_sender(settings):
    """Send packets at settings['rate'] Hz, applying lag.decide_fate to each."""
    # TODO
    raise NotImplementedError


def run_receiver(settings):
    """Receive packets, detect gaps by sequence number, reconstruct with each method."""
    # TODO
    raise NotImplementedError


def main():
    banner = pyfiglet.figlet_format("PACKET RECONSTRUCTION")
    print(banner)
    print("-" * 80)

    settings = get_settings()
    print(settings)


if __name__ == "__main__":
    main()
