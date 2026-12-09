# Verilen bir listedeki sayıların ortalamasını hesaplayan bir lambda ifadesi yazınız.
get_average = lambda nums: sum(nums) / len(nums) if nums else 0
numbers = [1,2,3,4,5]  
aveg = get_average(numbers)
print(f"{numbers} sayilarinin ortalamasi :{aveg}")