def topla (a,b):
    if not isinstance(a, (int, float)) or not isinstance(b, (int, float)):
        return (f"parametreler: '{a}' ve '{b}'. Her iki parametre de sayısal olmalıdır.")
    return a + int(b)
    

def ortalama(notlar):
    try:
        toplam = sum(notlar)
        adet = len(notlar)
        ortalama = toplam / adet
        return ortalama
    except ZeroDivisionError:
        return ("Notlar listesi boş. Ortalama hesaplanamaz.")
  
    except TypeError as e:
        return (f"Geçersiz veri tipi: {e}. \nLütfen sayısal değerler içeren bir liste sağlayın.")
        
