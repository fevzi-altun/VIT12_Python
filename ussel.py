import random
x="\u0033"
y="\u00B2"
a=5
a&=2
def iki_uzeeri_sekiz():
    for i in random.randrange(7):
        a += i**2
        return a

print(iki_uzeeri_sekiz)

