import io
import os

dosya_yolu = "ornek_akisi.txt"

# 1. Yazma ve okuma yapabileceğimiz bir dosya açalım ("w+" -> okuma + yazma, varsa sıfırlar)
f = open(dosya_yolu, mode="w+", encoding="utf-8")

# readable() ve writable(): Akış okunabilir / yazılabilir mi?
print("readable():", f.readable())
print("writable():", f.writable())

# isatty(): Akış terminal/TTY gibi etkileşimli mi? (Dosyada genellikle False döner)
print("isatty():", f.isatty())

# fileno(): İşletim sistemi düzeyindeki tam sayı dosya tanımlayıcısı (fd)
fd = f.fileno()
print("fileno():", fd)

# write(s): Dize yazar ve yazılan karakter sayısını döndürür
yazilan_karakter = f.write("Birinci satır\nİkinci satır\nÜçüncü satır\nDördüncü satır\n")
print("write() döndürdüğü karakter sayısı:", yazilan_karakter)

# writelines(lines): Satır listesini (sonuna \n ekleyerek) dosyaya yazar
f.writelines(["Beşinci satır\n", "Altıncı satır\n"])

# flush(): Yazma tamponunu diske/akışa boşaltır
f.flush()
print("flush() tamamlandı.")

# tell(): Mevcut imleç/konum (karakter/bayt konumu)
print("Yazma sonrası tell():", f.tell())

# seekable() ve seek(offset, from=SEEK_SET): Rastgele erişim ve konum değiştirme
print("seekable():", f.seekable())
f.seek(0, os.SEEK_SET)  # Dosyanın en başına dön (0)
print("seek(0) sonrası tell():", f.tell())

# read(n): En fazla n karakter okur (n verilmezse/negatifse sona kadar okur)
print("read(13) ->", repr(f.read(13)))
print("Kalan read() ->", repr(f.read()))

# Tekrar başa dönüp readline() ve readlines() deneyelim
f.seek(0)
print("readline() ->", repr(f.readline()))          # İlk satır
print("readline(6) ->", repr(f.readline(6)))        # İkinci satırdan en fazla 6 karakter/bayt

f.seek(0)
print("readlines() ->", f.readlines())              # Kalan satırların listesi

f.seek(0)
print("readlines(25) ->", f.readlines(25))          # Yaklaşık 25 karakter/bayt sınırına kadar satırlar

# truncate(size=None): Boyutu yeniden boyutlandırır
f.seek(14)
yeni_boyut = f.truncate()  # Mevcut konumda (14) keser
print("truncate() sonrası yeni konum/boyut:", yeni_boyut)

f.seek(0)
print("Kırpılmış dosya içeriği:", repr(f.read()))

# detach(): TextIOWrapper'ın altındaki ikili (binary) tamponu ayırır ve döndürür
# Dikkat: detach() çağrıldıktan sonra metin akışı 'f' artık kullanılamaz hale gelir!
# Önce metin akışını kapatmak istiyorsak detach'ten ÖNCE yapmalıyız:
f.close()
f.close()  # İkinci çağrı etkisizdir ve hata vermez
print("Metin akışı 'f' kapalı mı?:", f.closed)

# detach() örneğini göstermek için ayrı bir dosya/akış açalım:
f2 = open(dosya_yolu, mode="r+b")  # veya mode="w+", encoding="utf-8"
ikili_tampon = f2.detach()
print("detach() ile ayrılan ikili tampon:", type(ikili_tampon))

# Artık f2 ayrıldığı için yalnızca ikili_tampon üzerinden kapatma yapılır:
ikili_tampon.close()
print("İkili tampon kapalı mı?:", ikili_tampon.closed)