import io
import os

dosya_adi = "tampon_ornegi.txt"

# 1. Diskte 'tampon_ornegi.txt' dosyasını ikili (binary) okuma+yazma modunda açalım
# ("w+b" yoksa oluşturur, varsa içini sıfırlar)
ham_dosya_akisi = open(dosya_adi, mode="w+b")

# 2. Üzerine UTF-8 metin akışı (TextIOWrapper) saralım
# write_through=False varsayılanıyla veriler önce metin/tampon katmanında birikir
metin_akisi = io.TextIOWrapper(ham_dosya_akisi, encoding="utf-8")

metin_akisi.write("Merhaba tampon_ornegi.txt!\n")
metin_akisi.write("Bu satırlar önce metin akışı/tampon üzerinden geçiyor.\n")

# flush() çağrılmadan önce diskteki/alttaki akıştaki güncel durumu kontrol edelim
print("flush() ÖNCESİ ham_dosya_akisi boyutu:", os.path.getsize(dosya_adi), "bayt")

# Tamponu boşaltalım -> veriler alttaki ikili akışa ve diske aktarılır
metin_akisi.flush()
print("flush() SONRASI ham_dosya_akisi boyutu:", os.path.getsize(dosya_adi), "bayt")

# 3. detach(): metin katmanının altındaki ikili tamponu/akışı ayırır ve döndürür
ayrilan_tampon = metin_akisi.detach()
print("detach() ile ayrılan nesne tipi:", type(ayrilan_tampon))

# Artık ayrilan_tampon doğrudan bytes (ikili veri) ile çalışır
ayrilan_tampon.seek(0, io.SEEK_END)
yazilan_bayt = ayrilan_tampon.write(b"[detach sonrasi dogrudan yazilan bayt satiri]\n")
print("Doğrudan yazılan bayt sayısı:", yazilan_bayt)

# Dosyanın başına dönüp tüm içeriği bayt olarak okuyalım
ayrilan_tampon.seek(0)
tum_icerik = ayrilan_tampon.read()
print("\n--- tampon_ornegi.txt İçeriği (bytes) ---")
print(tum_icerik)

print("\n--- tampon_ornegi.txt İçeriği (UTF-8 metin) ---")
print(tum_icerik.decode("utf-8"))

# ayrilan_tampon kapatıldığında alttaki dosya akışı da kapanır ve tampon diske yazılır
# (metin_akisi ayrıldığı için ona close() çağırmıyoruz)
ayrilan_tampon.close()
print("ayrilan_tampon kapalı mı?:", ayrilan_tampon.closed)