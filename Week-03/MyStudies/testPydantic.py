from pydantic import BaseModel, Field

class Adres(BaseModel):
    sehir: str = Field(min_length=2)
    posta_kodu: str = Field(pattern=r"^\d{5}$")

class Musteri(BaseModel):
    isim: str = Field(min_length=1)
    yas: int = Field(ge=18, description="18 yaş ve üzeri olmalıdır")
    adres: Adres

m = Musteri(
    isim="Deniz",
    yas=28,
    adres={"sehir": "Ankara", "posta_kodu": "06100"},
)
print(m.adres.sehir)          # Ankara
print(m.model_dump())         # Sözlük çıktısı
print(m.model_dump_json())    # JSON string çıktısı