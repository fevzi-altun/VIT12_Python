def duzlestir_karisik(veri, dict_modu="values"):
    if isinstance(veri, dict):
        if dict_modu == "keys":
            kaynak = veri.keys()
        elif dict_modu == "items":
            kaynak = veri.items()
        else:
            kaynak = veri.values()

        for oge in kaynak:
            yield from duzlestir_karisik(oge, dict_modu=dict_modu)

    elif isinstance(veri, (list, tuple, set)):
        for oge in veri:
            yield from duzlestir_karisik(oge, dict_modu=dict_modu)

    else:
        yield veri


karisik_veri = [
    1,
    (2, [3, {"a": 4, "b": [5, 6]}]),
    {"x", "y"},
    {"nested": {"c": 7}},
    "metin",
]

sonuc = list(duzlestir_karisik(karisik_veri))
print(sonuc)
# 'x' ve 'y' kümeden geldiği için sıraları çalıştırmaya göre değişebilir
"""
2. Dikkat Edilmesi Gereken Kritik Noktalar
Küme (set) sırasızdır: {"x", "y"} gibi bir yapıdan gelen elemanların 
sırası sabitlemek isteniyorsa sorted(...) kullanabilirsin (ancak 
elemanlar ın karşılaştırılabilir tipte olması gerekir).

Sözlük (dict) tercihi: dict_modu="values" değerleri düzleştirir; 
dict_modu="items" ise her çifti (anahtar, deger) tuple'ı olarak 
açar ve içindeki listeleri de düzleştirir.

Döngüsel referans (cycle) riski: Bir liste veya sözlük kendi içine 
referans veriyorsa (a.append(a)), özyinelemeli fonksiyon sonsuz 
döngüye girip RecursionError verir. Güvenli olması için ziyaret 
edilen nesnelerin id(oge) değerlerini bir seen kümesinde takip 
edebilirsin.
"""

"""
bunun icin asagidaki kod calistirilabilir

Döngüsel referanslarda sonsuz özyinelemeyi önlemek için 
kapsayıcı (dict, list, tuple, set) nesnelerin id(oge) 
değerlerini seen kümesinde tutabilirsin.

Kritik bir ayrıntı var: Bir kapsayıcıya girmek için 
seen.add(nesne_id) yaparsan, o kapsayıcıdan çıkarken 
seen.remove(nesne_id) yapmalısın. 
Aksi halde aynı alt liste veya sözlük iki farklı 
yerde ortak (paylaşılan, ama döngüsel olmayan) 
bir eleman olarak geçerse ikinci geçişte yanlışlıkla atlanır.
"""
def duzlestir_guvenli(veri, dict_modu="values", seen=None):
    if seen is None:
        seen = set()

    if isinstance(veri, dict):
        nesne_id = id(veri)
        if nesne_id in seen:
            return
        seen.add(nesne_id)
        try:
            if dict_modu == "keys":
                kaynak = veri.keys()
            elif dict_modu == "items":
                kaynak = veri.items()
            else:
                kaynak = veri.values()

            for oge in kaynak:
                yield from duzlestir_guvenli(oge, dict_modu=dict_modu, seen=seen)
        finally:
            seen.remove(nesne_id)

    elif isinstance(veri, (list, tuple, set)):
        nesne_id = id(veri)
        if nesne_id in seen:
            return
        seen.add(nesne_id)
        try:
            for oge in veri:
                yield from duzlestir_guvenli(oge, dict_modu=dict_modu, seen=seen)
        finally:
            seen.remove(nesne_id)

    else:
        yield veri


# Döngüsel referans testi
a = [1, 2]
a.append(a)
d = {"k": a}
a.append(d)

print(list(duzlestir_guvenli(a)))
# [1, 2] -> döngüsel referanslar atlanır, RecursionError oluşmaz
