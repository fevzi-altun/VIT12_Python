# Verilen listenin elemanları olan tuple'ları sayılara göre 
# büyükten küçüğe sıralayınız.

myList = [(2,1,4),(10,16,2), (10,8,4,-2)]

sorted_inner = list(map(lambda tup: tuple(sorted(tup, reverse=True)), myList))
print(sorted_inner)

# listeyi de tupple lara gore siralamak isteresek:

sorted_inner = list(map(lambda tup: tuple(sorted(tup, reverse=True)), myList))
print(sorted(sorted_inner, reverse=True))

unsorted_list = [('English', 88), ('Science', 90), ('Maths', 97), ('Social sciences', 82)]

# Küçükten büyüğe (artan sırada)
sorted_asc = sorted(unsorted_list, key=lambda item: item[1])
print(sorted_asc)
    # [('Social sciences', 82), ('English', 88), ('Science', 90), ('Maths', 97)]

# Büyükten küçüğe (azalan sırada)
sorted_desc = sorted(unsorted_list, key=lambda item: item[1], reverse=True)
print(sorted_desc)
   # [('Maths', 97), ('Science', 90), ('English', 88), ('Social sciences', 82)]