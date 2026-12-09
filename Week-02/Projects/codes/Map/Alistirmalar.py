import math
# _________alistirma 1________
# math modülünü kullanarak 
# verilen listenin karekökünü hesaplayan fonksiyon yazınız.
numbers = [9, 16, 25.5, 36, 144]
sqrs = list(map(lambda x: round(math.sqrt(x),2), numbers))
print(sqrs)

# _________alistirma 2________
# Verilen listedeki elemanların tek mi çift mi 
# olduklarını liste olarak yazdırınız. (map ve lambda kullanınız.)
numbers = [1, 2, 3, 4, 5]
odd_even = list(map(lambda x: "Tek" if x % 2 == 1 else "Çift", numbers))
print(odd_even)

# reduc function
import functools
letters = ["H", "E", "L", "L", "O"]
word = functools.reduce(lambda x,y: x + y,letters)
print(word)
factorial = [5,4,3,2,1]
result = functools.reduce(lambda x, y: x * y, factorial)
print(result)