a1 = ['a', 'b', 'c']
a2 = ['d', 'e', 'f']
print(*zip(a1, a2))

for a, b in zip(a1, a2):
    print(a, b)

isimler = ['ahmet', 'mehmet', 'zeynep', 'ilker']
yaşlar = [25, 40, 35, 20]
for i, y in zip(isimler, yaşlar):
    print(f'isim: {i} / yaş: {y}')

print(vars(str))

aa = "mystring"
aa.removeprefix