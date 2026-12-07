import socket

BUFFER_SIZE = 4096  # largest packet is 13 + 8 * 255 = 2053 bytes

def make_sender_socket():
    return socket.socket(socket.AF_INET, socket.SOCK_DGRAM)


def make_receiver_socket(host, port, timeout):
    sock = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)
    try:
        sock.bind((host, port))
    except OSError:
        sock.close()
        raise OSError("Port already in use!")
    sock.settimeout(timeout)
    return sock


def send_packet(sock: socket.socket, raw_packet, address):
    sock.sendto(raw_packet, address)


def receive_packet(sock: socket.socket):
    try:
        (raw_packet, _) = sock.recvfrom(BUFFER_SIZE) # BLOCKING CALL
    except socket.timeout:
        return None

    
    return raw_packet

def should_drop(drop_prob, rng):
    return rng.random() < drop_prob
