from pathlib import Path
import struct

try:
  s1 = 1,555,576,676,567,567,556
  s2 = 999999999999999

  dosya_yolu = Path.home() / "sayilar.bin"
  paket = struct.pack("<qq", s1, s2)

  dosya_yolu.write_bytes(paket)
  veri = dosya_yolu.read_bytes()

  print("Dosya:", dosya_yolu)
  print("Bayt sayisi:", len(veri))
  print("Hex:", " ".join(f"{b:02X}" for b in veri))
  print("Byte listesi:", list(veri))
except Exception as e:
  print("Hata olustu:", type(e).__name__, e)