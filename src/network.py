import socket
import random

BUFFER_SIZE = 4096  # largest packet is 13 + 8 * 255 = 2053 bytes

# instantiates and returns a socket instance 
def make_sender_socket():
    return socket.socket(socket.AF_INET, socket.SOCK_DGRAM)

# instantiates a socket instance, binds to the host and port, sets timeout, then returns
def make_receiver_socket(host, port, timeout):
    sock = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)
    try:
        sock.bind((host, port))
    except OSError as error:
        sock.close()
        raise error
    sock.settimeout(timeout)
    return sock


# Sends raw bytes over the socket
def send_packet(sock: socket.socket, raw_packet, address):
    sock.sendto(raw_packet, address)

#Blocking call that waits for packet
def receive_packet(sock: socket.socket):
    try:
        (raw_packet, _) = sock.recvfrom(BUFFER_SIZE) # BLOCKING CALL
    except socket.timeout:
        return None
    
    return raw_packet

def should_drop(drop_prob):
    return random.random() < drop_prob
