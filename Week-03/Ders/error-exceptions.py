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

metin = "Python JAVA SQL"
kelimeler = metin.split()
try:
    print([kelime.lower() for kelime in kelimeler])  # ['python', 'java', 'sql']
    print(kelimeler.split())  # 'list' object has no attribute 'split'
    
except Exception as e:
    print(f"Bir hata oluştu: {e}")
