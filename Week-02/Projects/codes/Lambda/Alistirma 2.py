#  Verilen bir liste içindeki tek sayıları filtreleyen bir lambda ifadesi yazın.
nums = [2,3,4,5,6]

tek_sayilar = lambda odds: list(filter(lambda odds: odds % 2 == 1, odds))

print(tek_sayilar(nums))

#  diger cozum

is_odd = lambda num: num % 2 == 1
filter_odds = lambda odds: list(filter(is_odd, nums))
print(filter_odds(nums))
