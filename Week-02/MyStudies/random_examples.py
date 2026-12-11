import random

def sayi_üret(başlangic=0, bitis=500, adet=6):
    sayilar = set()

    while len(sayilar) < adet:
        sayilar.add(int(random.randint(başlangic, bitis)))
        #print(sayilar)

    return sayilar

for i in range(1,11):
    print(sayi_üret())