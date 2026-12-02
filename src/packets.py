"""
Each packet has (seq, timestamp, *values) packaged into bytes and sent over UDP
"""
import struct

"""
STRUCT LIBRARY FORMAT STRING
! - Network packet structure
I - unsigned 32 bit int
d - 64 bit float
B - unsigned 8 bit int
"""
HEADER_FORMAT = "!IdB"
HEADER_SIZE = struct.calcsize(HEADER_FORMAT)

# Packages packet contents into bytes
def package_packet(seq: int, timestamp: float, values) -> bytes:
    if len(values) == 0 or len(values) > 255:
        raise ValueError("Length of values is zero")

    raw_packet = struct.pack(f"!IdB{len(values)}d", seq, timestamp, len(values), *values)
    return raw_packet

# Unpacks packet from bytes to a struct
def unpackage_packet(raw_packet: bytes):
    if len(raw_packet) < HEADER_SIZE:
        print("Rejected a packet with a malformed header, continuing...")
        return None

    (seq, timestamp, count) = struct.unpack_from(HEADER_FORMAT, raw_packet)
    if len(raw_packet) != HEADER_SIZE + 8 * count or count == 0:
        print("Rejected a packet with missing values, continuing...")
        return None

    values = struct.unpack_from(f"!{count}d", raw_packet, HEADER_SIZE)
    
    return (seq, timestamp, count, [*values])