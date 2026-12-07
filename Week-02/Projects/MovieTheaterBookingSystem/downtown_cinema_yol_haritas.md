# Downtown Cinema — Geliştirme Yol Haritası

## Adım 1: Veri Yapılarını Tasarla (Hafta 1–2 Kısıtları)
Kodu yazmadan önce hangi verinin hangi yapıda tutulacağına karar ver; her veri yapısının amaca uygun olması puanlamada kritiktir:

* **Set (`set`):** Bir filmin türlerini tutmak için kullan (aynı tür bir filmde iki kez bulunamaz ve tür aramaları kolaylaşır).
* **Dictionary (`dict`):** Filmleri başlık/ID'ye göre, müşterileri ve sipariş geçmişlerini müşteri adına göre, büfe menüsünü ise ürün adına göre hızlıca indekslemek için kullan.
* **List (`list`):** Bir filmin seanslarını, bir müşterinin geçmiş siparişlerini veya aktif sepetteki büfe kalemlerini sırayla tutmak için kullan.
* **Tuple (`tuple`):** Değişmemesi gereken sabit kayıtlar için kullan; örneğin bir seansın `(saat, bilet_fiyati, kalan_koltuk)` bilgisi veya sepetteki `(urun_adi, adet, birim_fiyat)` kalemi.

---

## Adım 2: Özyineli (Recursive) Ücret Hesaplamayı Kur
Muhasebenin istediği kuralda **%5 hizmet bedeli**, **%2 rezervasyon bedeli** ve **%1 şehir vergisi** önceki adımın toplamı üzerine sırayla eklenir:

* Oranları `(0.05, 0.02, 0.01)` şeklinde bir `tuple` içinde tut.
* **Temel durum (Base case):** Oran listesi bittiğinde o anki `tutar` değerini döndür.
* **Özyineli adım (Recursive step):** İlk oranı al, `yeni_tutar = tutar * (1 + oran)` hesapla ve kalan oranlarla fonksiyonu tekrar çağır.
* **Doğrulama:** Örnek fişteki `$33.00` ara toplamın adım adım işlenerek doğru sonuca ulaştığını test et.

---

## Adım 3: Fonksiyonları Tek Sorumluluk İlkesiyle Böl
En az **12 ayrı fonksiyon** yaz ve her birinin tek bir net işi olsun:

* **Film ve Arama:** Film ekleme, türe göre filtreleme, maksimum fiyata göre filtreleme.
* **Sipariş ve Bilet:** Koltuk müsaitliği kontrolü, bilet ekleme, büfe ürünü ekleme, ara toplam hesaplama, özyineli ücret hesaplama.
* **Ödeme, Geçmiş ve Raporlama:** Fiş yazdırma (sütun hizalı), koltuk ve satış sayacı güncelleme, müşteri geçmişine kaydetme, müşteri geçmişini görüntüleme, popülerlik raporu üretme, ana menü/girdi okuma.

---

## Adım 4: Fonksiyonel Araçları (`lambda`, `map`, `filter`, `reduce`) Yerleştir
Bu dört yapıyı yapay zorlamalarla değil, gerçek veri işleme adımlarına oturt:

* **`filter` + `lambda`:** Belirli bir türdeki veya belirli bir bilet fiyatının altındaki filmleri/seansları süzmek için.
* **`map` + `lambda`:** Sepetteki kalemlerin satır tutarlarını (`adet * fiyat`) çıkarmak veya listedeki metinleri/fiyatları biçimlendirmek için.
* **`reduce` + `lambda`:** Bilet ve büfe satır tutarlarını tek bir ara toplama indirmek veya popülerlik raporunda toplam satışları toplamak için.

---

## Adım 5: "Olmaması Gereken" 4 Hata Senaryosunu Kilitle
Kullanıcı hatalarında programın çökmemesi ve kısa, anlaşılır mesaj vermesi gerekir:

1. Kalan koltuk sayısından fazla bilet istenirse işlemi reddet.
2. Seçili bir film olmadan ödeme (`checkout`) yapılmaya çalışılırsa engelle.
3. Sistemde olmayan müşteri veya film girilirse uyarı ver.
4. Hiç film bulunmayan bir tür aranırsa hata vermeden *"no results"* (sonuç bulunamadı) mesajı göster.
5. Sayısal girişlerde (`int`/`float`) geçersiz metin girilmesi ihtimaline karşı `try / except ValueError` blokları ekle.

---

## Adım 6: Fiş Formatını ve Uçtan Uca Akışı Test Et
* Örnek fişteki gibi sol sütunda açıklama, sağ sütunda hizalı tutar (`$20.00`, `$36.30`) olacak şekilde f-string genişlik hizalama (`:<24` ve `:>.2f`) kullan.
* Tek bir tam senaryo (**film ekle → arama yap → bilet ve büfe ekle → ödeme al → müşteri geçmişine ve popülerlik raporuna bak**) koşarak tüm rubrik maddelerini doğrula.