import sys


def bolme_islemleri(degerler: list, bolen: float) -> list[float]:
    sonuclar = []

    for deger in degerler:
        try:
            sayi = float(deger)
            oran = sayi / bolen
        except (ValueError, TypeError, ZeroDivisionError):
            print(f"[HATA] '{deger}' işlenemedi -> {sys.exc_info()[0].__name__}")
        else:
            sonuclar.append(oran)
            print(f"[TAMAM] {sayi} / {bolen} = {oran:.2f}")
        finally:
            print(f"--- '{deger}' için adım tamamlandı ---")

    return sonuclar


girdi_listesi = [10, "20", "hatali", None, 5]
basarili_sonuclar = bolme_islemleri(girdi_listesi, 2)
print("Geçerli sonuçlar:", basarili_sonuclar)