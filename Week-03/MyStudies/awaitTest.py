import asyncio


# 1. Özel bir Awaitable sınıf (__await__ tanımlı)
class GeriSayimAwaitable:
    def __init__(self, saniye: int):
        self.saniye = saniye

    def __await__(self):
        # __await__, bir iterator/generator döndürmelidir
        async def _bekle():
            await asyncio.sleep(self.saniye)
            return f"{self.saniye} sn'lik özel awaitable tamamlandı"

        return _bekle().__await__()


# 2. Coroutine fonksiyon (async def)
async def veri_getir(kaynak_id: int) -> str:
    print(f"[Coroutine] Kaynak {kaynak_id} bekleniyor...")
    await asyncio.sleep(0.5)  # 'await' ile beklerken diğer işlere zaman tanır
    return f"Kaynak-{kaynak_id} verisi"


# 3. Asenkron üreteç (Async Generator -> async for ve anext() ile tüketilir)
async def akis_ureteci():
    for i in range(1, 4):
        await asyncio.sleep(0.3)
        yield f"Parça #{i}"


async def main():
    # 'veri_getir(1)' çağrısı henüz kodu çalıştırmaz; bir COROUTINE nesnesi üretir
    coro = veri_getir(1)
    print("Tip kontrolü:", type(coro))  # <class 'coroutine'>

    # 'await' coroutine'i çalıştırır ve sonucunu alır
    sonuc = await coro
    print("Sonuç:", sonuc)

    # Özel 'awaitable' nesnesini 'await' ile bekleme
    ozel_sonuc = await GeriSayimAwaitable(1)
    print(ozel_sonuc)

    # 'anext()' ile asenkron akıştan tek tek öğe çekme
    akis = akis_ureteci()

    ilk_parca = await anext(akis)
    print("anext ile ilk parça:", ilk_parca)

    ikinci_parca = await anext(akis)
    print("anext ile ikinci parça:", ikinci_parca)

    # Akış bittiğinde StopAsyncIteration yerine varsayılan değer döndürmek için:
    _ = await anext(akis)  # üçüncü parça
    bitis_degeri = await anext(akis, "Akış tamamlandı (varsayılan)")
    print("anext varsayılan:", bitis_degeri)


asyncio.run(main())