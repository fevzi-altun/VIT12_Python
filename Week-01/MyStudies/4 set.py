import random
kardiz = "işletim stem çekirdeği"

kume = set(kardiz)
print((kume))
liste = ["elma", "armut", "elma", "kiraz",
        "çilek", "kiraz", "elma", "kebap"]


for i in set(liste):
    print(f"{i} listede {liste.count(i)} kez geçiyor!")

liste = [random.randint(0, 1000) for i in range(100)]
yüzden_küçük_sayılar = [i for i in liste if i < 100]
print(yüzden_küçük_sayılar)
print(type(yüzden_küçük_sayılar))
küme = {i for i in liste if i < 100}
print(küme)
print(type(küme))
dir(set)
for i in dir(set):
    if "__" not in i:
        print(i)
k1 = set([1, 2, 4, 3])
k2 = set([1, 3, 5])
print(f"Kesisim kumesi :{k1.intersection(k2)}")
k1.difference_update(k2)
print(k1)
print(k2)

k1.remove(2)
print(k1)

k1.discard(2) # hata vermez
print(k1)

tr = "şçöğüıŞÇÖĞÜİ"

parola = input("Sisteme giriş için bir parola belirleyin: ")

if set(tr) & set(parola): #intersection yapar
    print("Parolanızda Türkçe harfler kullanmayın!")

else:
    print("Parolanız kabul edildi!")

list_a = ["Action", "Comedy", "Sci-Fi", "Comedy"]
list_b = ["Comedy", "Drama", "Sci-Fi"]

set_a = set(list_a)
set_b = set(list_b)
print(f"Set a:{set_a}")
print(f"set_b:{set_b}")
# 1. Ortak elemanlar (kesişim)
print(f"list_a'da ve list_b'de olanlar: & {set_a & set_b}\n")
  # {'Comedy', 'Sci-Fi'}

# 2. list_a'da olup list_b'de olmayanlar (fark)
print(f"list_b'da olup list_a'de olmayanlar: - {set_b - set_a}\n")
 # {'Action'}

# 3. İki taraftan birinde olup diğerinde olmayanlar (simetrik fark)
print(f"İki taraftan birinde olup diğerinde olmayanlar: ^ {set_a ^ set_b}\n")
print(f"Symetric difference {set_a.symmetric_difference(set_b)}\n")
  # {'Action', 'Drama'}

# 4. Ortak eleman var mı? (ayrık mı?)
print(f"ortak eleman yoktur: (isdisjoint): {set_a.isdisjoint(set_b)}\n")
  # False (ortak eleman var)

# 5. Aynı benzersiz elemanlara mı sahipler?
print(f"Aynı benzersiz elemanlara mı sahipler?: (==) {set_a == set_b}\n")  # False