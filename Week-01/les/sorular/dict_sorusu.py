my_dict = {"kisiler": [], "yaslar": []}

kisi_sayisi = int(input("Kac kisi bilgisi gireceksiniz? "))

for i in range(kisi_sayisi):
    kisi = input(f"{i + 1}. kisinin ismini giriniz: ")
    yas = int(input(f"{i + 1}. kisinin yasini giriniz: "))
    my_dict["kisiler"].append(kisi)
    my_dict["yaslar"].append(yas)
print(my_dict)