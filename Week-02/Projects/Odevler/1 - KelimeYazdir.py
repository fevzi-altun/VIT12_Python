"""
Verilen bir kelimeyi belirtilen kez ekrana yazdıran 
Python fonksiyonu yazınız.
"""
def PrintUpTo(word: str, times: int):
    if times < 1:
        return
    else:
        for i in range(times):
            print(word)
PrintUpTo("Fevzi", 3)