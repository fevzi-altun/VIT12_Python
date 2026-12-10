def sinirsiz(*parametreler):
    sonuc = 1
    for i in parametreler:
        sonuc *= i
    print(parametreler)
    return(sonuc)

aa = sinirsiz(1,2,3)
print(aa)
print(sinirsiz("F", 1,2,3,4))

def fonksiyon(**parametreler):
    print(parametreler)
    return parametreler

print(type(fonksiyon(isim="Ahmet", soyisim="Öz", meslek="Mühendis", şehir="Ankara")))

def kayıt_oluştur(**bilgiler):
    print("-"*30)

    for anahtar, değer in bilgiler.items():
        print(f"{anahtar:<10}: {değer:>18}")
        print("-"*30)

kayıt_oluştur(ad="Fırat", soyad="Özgül", şehir="İstanbul", tel="05333213232")

def karşılık_bul(*args, **kwargs):
    for sözcük in args:
        if sözcük in kwargs:
            print(f"{sözcük} = {kwargs[sözcük]}")
        else:
            print(f"{sözcük} kelimesi sozlukte yok!")

sozluk = {"kitap"      : "book",
          "bilgisayar" : "computer",
          "programlama": "programming"}

karşılık_bul("kitap", "bilgisayar", "programlama", "fonksiyon", **sozluk)


dd




karşılık_bul(aa **sozluk)



karşılık_bul("kitap", "bilgisayar", "programlama", "fonksiyon", **sozluk)
karşılık_bul("kitap", "bilgisayar", "programlama", "fonksiyon", **sozluk)

