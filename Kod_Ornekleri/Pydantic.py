import json
from pydantic import BaseModel, Field, TypeAdapter, ValidationError


class Kisi(BaseModel):
    id: int = Field(..., gt=0)
    ad: str = Field(..., min_length=2)
    yas: int = Field(..., ge=0, le=130)
    aktif: bool = True


# Birden fazla kayıt içeren JSON listesi
ham_json = """
[
    {"id": 1, "ad": "Ali", "yas": 23},
    {"id": "2", "ad": "Ayse", "yas": 24, "aktif": false},
    {"id": 3, "ad": "Omer", "yas": 25}
]
"""

kisi_listesi_adapter = TypeAdapter(list[Kisi])

try:
    kisiler = kisi_listesi_adapter.validate_json(ham_json)
    for kisi in kisiler:
        print(kisi.id, kisi.ad, kisi.yas, kisi.aktif)
except ValidationError as exc:
    print("Doğrulama hatası:", exc.errors())

#yanlis bir JSON dosyasindan alinacak hata ornegi
hatali_json = """
[
    {"id": 1, "ad": "Ali", "yas": 23},
    {"id": 2, "ad": "A", "yas": -3}
]
"""

try:
    kisi_listesi_adapter.validate_json(hatali_json)
except ValidationError as exc:
    print(exc.errors())
    # Örneğin 1. indeksteki (ikinci kayıt) 'ad' ve 'yas' alanlarındaki hataları gösterir