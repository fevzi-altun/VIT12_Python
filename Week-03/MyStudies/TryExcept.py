
import sys
randomList = [3, 'a', 0, 2]

for entry in randomList:
    try:
        print("Giriş", entry)
        r = 1/int(entry)
        print("Giriş ", entry, " icin Sonuc ==>", r)
        
    except:
        print("Oops!", sys.exc_info()[0], "occurred.")
        print("Sonraki giriş")
        print()
        