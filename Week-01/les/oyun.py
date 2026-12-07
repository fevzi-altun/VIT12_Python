# # sayi = int(input("bir sayi giriniz"))
# if sayi < 0:
#     print("Sayi negatiftir")
# elif sayi == 0:
#     print("Sayi 0 a esittir")
# else:
#     print("sayi pozitiftir")

# kelime = input("bir kelime yaziniz")

# for harf in kelime:
#     print(harf)

# x=0
# while x < len(kelime):
#     print(kelime[x])
#     x = x + 1
# for sayi in range(1,100):
#     if sayi % 3 == 0 and sayi % 4 == 0:
#         print(sayi)
# sayi = 7
# tahmin = int(input("1 ile 10 arasinda bir sayi giriniz :"))
# #if not tahmin.is_integer():
    
# while not (0 > tahmin) and (tahmin >= 10):
#     tahmin = int(input("hatali giris, lutfen 1 ila 10 arasinda bir sayi giriniz :"))
    
# deneme_sayisi = 0
# while tahmin != sayi:
#     tahmin = int(input("1 ile 10 arasinda bir sayi giriniz :"))
#     deneme_sayisi += 1
# else:
#     print(f"tebrikler {deneme_sayisi}. denemede sayiyi buldunuz: {tahmin}")
students =["Ali", "Ayse", "Mehmet","kemal"]
ages = [14, 15, 16,17]

if len(students) == len(ages):
    for x in range(len(students)):
        print(f"{students[x]} - {ages[x]} yaşında")
else:
    print("ogrenci ve yaslar toplamlari ayni degil")