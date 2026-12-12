import locale
# locale.setlocale(locale.LC_ALL, 'tr_TR') #GNU/Linux

for loc in ("tr_TR.UTF-8", "tr_TR", "Turkish_Turkey.1254", "tr-TR"):
    try:
        locale.setlocale(locale.LC_COLLATE, loc)
        break
    except locale.Error:
        pass
isimler = ['ahmet', 'çiğdem', 'ışık', 'şebnem', 'zeynep', 'selin']
print(sorted(isimler))

alfabe = "abcçdefgğhıijklmnoöprsştuüvyz"
sira = {harf: i for i, harf in enumerate(alfabe)}

isimler = ["ahmet", "çiğdem", "ışık", "şebnem", "zeynep", "selin"]
print(sorted(isimler, key=lambda kelime: [sira.get(h, len(alfabe)) for h in kelime.lower()]))

harfler = 'abcçdefgğhıijklmnoöprsştuüvyz'
çevrim = {i: harfler.index(i) for i in harfler}

def sırala(kelime):
    return ([çevrim.get(kelime[i]) for i in range(len(kelime))])
isimler = ['ahmet', 'can', 'iskender', 'cigdem',
           'ismet', 'ismail', 'ismit', 'çiğdem',
           'ismıt', 'ışık', 'şule']

print(*sorted(isimler, key=sırala), sep='\n')

elemanlar = [('ahmet',       33,    'karataş'),
             ('mehmet',      45,    'arpaçbahşiş'),
             ('sevda',       24,    'arsuz'),
             ('arzu',        40,    'siverek'),
             ('abdullah',    30,    'payas'),
             ('ilknur',      40,    'kilis'),
             ('abdurrezzak', 40,    'bolvadin')]
def sırala(liste):
    return (liste[1], liste[2])
print(*sorted(elemanlar, key=sırala), sep='\n')

harfler = 'abcçdefgğhıijklmnoöprsştuüvyz'
çevrim = {i: harfler.index(i) for i in harfler}

def sırala(kelime):
    return ([çevrim.get(kelime[i]) for i in range(len(kelime))])

isimler = ['ahmet', 'can', 'iskender', 'cigdem',
           'ismet', 'ismail', 'ismit', 'çiğdem',
           'ismıt', 'ışık', 'şule']

print(*sorted(isimler, key=sırala), sep='\n')