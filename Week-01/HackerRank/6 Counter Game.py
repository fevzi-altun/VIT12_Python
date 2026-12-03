import math
import os
import random
import re
import sys

def is_power_of(n: int, b: int) -> bool:
    if n < 1 or b <= 1:
        return False
    while n % b == 0:
        n //= b
    return n == 1

def priorLowerPowerOfTwo(n):
    if n < 1 :
        return False
    a = 1
    while a < n:
        a=a*2
        if a > n:
            return a/2
def siraKimde(turns):
    if turns % 2 == 1:
        print("Sira Richard da")
    else:
        print("Sira Louise de")
def counterGame(n):
    if n < 1:
        return "Richard"
    turns=0 
    while n != 1:
        if is_power_of(n,2):
            n=n/2
            turns = turns + 1
            print(f"{siraKimde(turns)} son sayi {n}")
        else:
            n = n - priorLowerPowerOfTwo(n)
            turns = turns + 1
            print(f"{siraKimde(turns)} son sayi {n}")    
    if turns % 2 == 1 :
        return "Louise"
    else:
        return "Richard"  
print(counterGame(224))