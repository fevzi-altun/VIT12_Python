import struct

p = struct.pack("<qq", 11111, 999999999999999)
print(len(p), p, p.hex(" ").upper())