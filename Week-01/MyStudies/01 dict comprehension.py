# dictionary comprehension
# yeni_sozluk = {anahtar_ifadesi: deger_ifadesi for eleman in koleksiyon if kosul}
# { ... } süslü parantezleri ve : (iki nokta) kullanımı bunun 
# bir sözlük ürettiğini gösterir.
# Sol taraftaki ifade anahtarı (key), 
# sağ taraftaki ifade değeri (value) belirler

#Sol taraftaki ifade anahtarı (key), sağ taraftaki ifade değeri (value) belirler.
prices = [8.5, 11.0, 12.5]
indexed_prices = {f"Seans {i + 1}": price for i, price in enumerate(prices)}
print(indexed_prices)

"""
yukaridaki kod asagidaki kodla ayni

indexed_prices = {}
for i, price in enumerate(prices):
  indexed_prices[f"Seans {i + 1}"] = price
"""

"""
Yalnızca belirli şartı 
sağlayan elemanları sözlüğe almak için sonuna if ekleyebilirsin
"""
ticket_prices = {"Sabah": 8.5, "Öğlen": 10.0, "Akşam": 12.5}
budget_sessions = {
    name: price for name, price in ticket_prices.items() if price <= 10.0
}
print(budget_sessions)  # {'Sabah': 8.5, 'Öğlen': 10.0}

#dict sirayla yazdirma
dict2 = {"Ali": "Baskan", "Veli": "Yardimci", "Deli": "Maraba"}
for idx, (k, v) in enumerate(dict2.items(), start=1):
    print(f"{idx}. {k} - {v}")
