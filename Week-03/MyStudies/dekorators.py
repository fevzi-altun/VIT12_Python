def logla(func):
    def sarmalayici(*args, **kwargs):
        print(f"'{func.__name__}' çağrıldı.")
        return func(*args, **kwargs)
    return sarmalayici

@logla
def selamla(isim):
    return f"Merhaba, {isim}!"

print(selamla("Fevzi"))
# 'selamla' çağrıldı.
# Merhaba, Fevzi!

from abc import ABC, abstractmethod

class Sekil(ABC):
    @abstractmethod
    def alan(self) -> float:
        pass

class Daire(Sekil):
    def __init__(self, yaricap: float):
        self._yaricap = yaricap

    @property
    def yaricap(self) -> float:
        return self._yaricap

    @yaricap.setter
    def yaricap(self, deger: float) -> None:
        if deger < 0:
            raise ValueError("Yarıçap negatif olamaz.")
        self._yaricap = deger

    def alan(self) -> float:
        return 3.14159 * (self._yaricap ** 2)

    @classmethod
    def birim_daire(cls) -> "Daire":
        return cls(1.0)

    @staticmethod
    def bilgi() -> str:
        return "Daire alanı pi * r^2 ile hesaplanır."

myDaire = Daire.birim_daire()
print(myDaire.alan())  # 3.14159    
yourDaire = Daire(5)
print(yourDaire.alan())  # 78.53975 
print(Daire.bilgi())  # Daire alanı pi * r^2 ile hesaplanır.
print(yourDaire.yaricap)  # 5
myDaire.yaricap = 10
print(myDaire.alan())  # 314.159


def rota_yoneticisi():
    rotalar = {}

    def dekorator(yol):
        def sarmalayici(func):
            rotalar[yol] = func
            return func
        return sarmalayici

    dekorator.rotalar = rotalar
    return dekorator

rota = rota_yoneticisi()

@rota("/ana-sayfa")
def ana_sayfa():
    return "Hoş geldin!"
print(rota.rotalar)  # {'/ana-sayfa': <function ana_sayfa ...>}