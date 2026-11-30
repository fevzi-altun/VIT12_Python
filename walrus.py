def agir_hesapla(x):
     return x ** 3 + 10

sayilar = [1, 2, 3, 4, 5]

# agir_hesapla(x) her eleman için yalnızca 1 kez çalışır:
sonuclar = [sonuc for x in sayilar if (sonuc := agir_hesapla(x)) > 30]
print(sonuclar)  # [37, 74, 135]