# def my_function(ilk=0, second="Second", thr=True) -> bool | str:
#     if not ilk:
#         print(second)
#     elif ilk == 3:
#         print(thr)
# print(my_function(1, "ikinci", False))

def tanitim(adi, sehir):
    print(f"Adi :{adi}")
    print(f"Sehir : {sehir}")
tanitim("Ali", "Ankara")

def topla(*sayilar):
    return sum(sayilar)

liste = [10, 20, 30]
print(topla(*liste))  # 60


#dict key adlari ile paramtre adlari ayni olmali
def tanit(ad, yas, sayi=0):
    return f"{ad} ({yas})"

bilgi = {"ad": "Efe", "yas": 24}
print(tanit(**bilgi))  # Efe (24)

def kargo_ucreti_hesapla(sepet_tutari: float) -> float:
    if not isinstance(sepet_tutari, (int, float)) or isinstance(sepet_tutari, bool):
        raise TypeError("Sepet tutarı sayısal bir değer olmalıdır.")
    if sepet_tutari < 0:
        raise ValueError("Sepet tutarı negatif olamaz.")
    if sepet_tutari >= 500:
        return 0.0
    return 49.90


girdiler = [150, 600, -20, "100", True]

for veri in girdiler:
    try:
        ucret = kargo_ucreti_hesapla(veri)
        print(f"Girdi: {veri!r} -> Kargo: {ucret:.2f} TL")
    except (TypeError, ValueError) as hata:
        print(f"Girdi: {veri!r} -> Hata yakalandı: {hata}")

print(sum((2,3,1,2,3,1,2,3,1,2,3,1,2,3,1,2,3,1,2,3,1,2,3,1,2,3,1,2,3,
          1,2,3,1,2,3,1,2,3,1,2,3,1,2,3,1,2,3,1,2,3,1,2,3,1,2,3,
          1,2,3,1,2,3,1,2,3,1,2,3,1,2,3,1,2,3,1,2,3,1,2,3,1,2,3,1,2,3,1,2,3,
          1,2,3,1,2,3,1,2,3,1,2,3,1,2,3,1,2,3,1,2,3,1,2,3,1,2,3,
          1,2,3,1,2,3,1,2,3,1,2,3,1,2,3,1,2,3,1,2,3,1,2,3,1,2,3,1,2,3,
          1,2,3,1,2,3,1,2,3,1,2,3,1,2,3,1,2,3,1,2,3,
          1,2,3,1,2,3,1,2,3,1,2,3,1,2,3,1,2,3,1,2,3,
          1,2,3,1,2,3,1,2,3,1,2,3,1,2,3,1,2,3,1,2,3,
          1,2,3,1,2,3,1,2,3,1,2,3,1,2,3,1,2,3,1,2,3)))


def indirim(fiyat, oran = 0):
    if oran == 0:
        return fiyat
    else:
        return fiyat - (fiyat * oran / 100)
print(indirim(100,50))

bes_ile_topla = lambda x, y=5: x-5 if x>10 else x * y
print(bes_ile_topla(3,10))

kubu = lambda x: x*x*x
print(kubu(5))

ilkHarf = lambda kelime: kelime[0]

print(ilkHarf("Ahmet"))

import math
sayilar = [25,63,100]
print(list(map(lambda x: math.sqrt(x), sayilar)))

def cift_sayilar(limit: int):
    print("Üreteç başladı.")
    for sayi in range(0, limit + 1, 2):
        print(f"  -> {sayi} üretiliyor...")
        yield sayi
    print("Üreteç bitti.")


gen = cift_sayilar(6)
print("Nesne oluşturuldu ama henüz sayı üretilmedi.")

print("İlk değer:", next(gen))   # 0 üretilir ve fonksiyon burada duraklatılır
print("İkinci değer:", next(gen))  # Kaldığı yerden devam eder, 2 üretir

print("Kalanlar için döngü:")
for cift in gen:                  # 4 ve 6 üretilir, sonra döngü biter
    print("Döngüden gelen:", cift)

liste = [("kalem", 5),("canta", 200)]
print(list(map(lambda x: x[1] < 100, liste)))
from functools import reduce
sayilar = [8, 3 ,11, 5]
print(reduce(lambda x, y: x if x < y else y , sayilar))
