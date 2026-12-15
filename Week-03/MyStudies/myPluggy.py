import pluggy

hookspec = pluggy.HookspecMarker("hesap_araci")
hookimpl = pluggy.HookimplMarker("hesap_araci")


class HesapSpec:
    """Ana uygulamanın sunduğu hook arayüzü."""

    @hookspec
    def tutar_donustur(self, tutar: float) -> float:
        """Gelen tutarı işleyip yeni değeri döndürür."""
        return tutar * 1.20

class KdvEklentisi:
    """Örnek bir eklenti uygulaması."""

    @hookimpl
    def tutar_donustur(self, tutar: float) -> float:
        return tutar * 1.20


pm = pluggy.PluginManager("hesap_araci")
pm.add_hookspecs(HesapSpec)
pm.register(KdvEklentisi())

sonuclar = pm.hook.tutar_donustur(tutar=100.0)
print(sonuclar)  # [120.0]