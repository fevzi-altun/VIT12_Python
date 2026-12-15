try:
    a = int(5)
    if a > 3:
        raise ValueError("Bu sayi 3 den buyuk")

except ValueError:
    print('Normal value deger')

def yas_kontrol(yas: int) -> None:
    if yas < 0:
        raise ValueError("Yaş negatif olamaz.")

try:
    yas_kontrol(-5)
except ValueError:
    print("Uyarı kaydedildi, hata yukarı aktarılıyor.")
    raise  # Orijinal ValueError korunarak yeniden fırlatılır