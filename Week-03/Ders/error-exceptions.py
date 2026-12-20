# adet = input("Adet: ")
# print(adet)
# try:
#     print(adet + 15)
# except ValueError:
#     print("Lütfen geçerli bir sayı girin.")
# except TypeError as hata:
#     print(f"{hata} Lütfen geçerli bir sayı girin.")



# while True:
#     yas = input("Yas: ")
#     if not yas or yas is None:
#         print("Lutfen Bir sayi giriniz")
#     if yas >= 18:
#         print("Yetiskin")
#     else:
#         print("18 yas alti")
#     break
# except ValueError:
#     print(f" Lutfen gecerli bir sayi giriniz:")

# if 5 > 3:
#     print(("Buyuk"))

# for i in range(3):
#     print(i)

# metin = "Python JAVA SQL"
# kelimeler = metin.split()
# try:
#     print([kelime.lower() for kelime in kelimeler])  # ['python', 'java', 'sql']
#     print(kelimeler.split())  # 'list' object has no attribute 'split'
    
# except Exception as e:
#     print(f"Bir hata oluştu: {e}")

# notlar = {"ada": 85, "mert": 72}
# try:
#     ad = input("Ad: ").strip().lower()
#     msg = f"Adi: {ad} \nNotu: {notlar[ad]}"
#     print("-" * 30)
#     print(msg)
#     print("-" * 30)
#     #print(notlar[ad])
# except KeyError:
#     print(f"'{ad}' adi bulunamadı.")

# def ortalama(notlar: int) -> int | str:
#     try:
#         toplam = sum(notlar)
#         adet = len(notlar)
#         ortalama = toplam / adet
#         return ortalama
#     except ZeroDivisionError:
#         print("Notlar listesi boş. Ortalama hesaplanamaz.")
#         return None
#     except TypeError as e:
#         print(f"Geçersiz veri tipi: {e}. \nLütfen sayısal değerler içeren bir liste sağlayın.")
#         return None
# for veri in ([70, 90], [] , [80, "iyi"]):
#     print(f" for {veri}: {ortalama(veri)}")
kayitlar = [["Ada", "85"], ["Can"], ["Ece", "yok"], ["Mert", "70"]]
sonuc ={}

for kayit in kayitlar:
    try:
        #sonuc[kayit[0]] = int(kayit[1]) if len(kayit) > 1 and kayit[1].isdigit() else None
        sonuc[kayit[0]] = int(kayit[1])
        
    except IndexError:
        print(f"{kayit[0]} icin index error")
    except ValueError:
        print(f"{kayit[0]} icin value error")
    except KeyError:
        print(f"{kayit[0]} icin key error")  
print(sonuc)
