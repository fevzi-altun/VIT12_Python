harfler = "abcçdefgğhıijklmnoöprsştuüvyz"
çevrim = {i: harfler.index(i) for i in harfler}

isimler = ["ahmet", "ışık", "ismail", "çiğdem", "can", "şule", "iskender"]

print(sorted(isimler, key=lambda x: çevrim.get(x[0])))