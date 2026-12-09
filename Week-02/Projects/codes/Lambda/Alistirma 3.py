# Verilen bir liste içindeki negatif sayıları filtreleyen bir lambda ifadesi yazın.
myList = [1,2,3,4,5,6,-3]
is_negative = lambda x: x<0
negative_nums = list(filter(is_negative, myList))
print(negative_nums)