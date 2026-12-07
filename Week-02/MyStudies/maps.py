numbers = [1, 2, 3, 4]
doubled = map(lambda x: x * 2, numbers)

# Prints the iterator object address
print(doubled)  # <map object at 0x...>
my_list = list(doubled)
# Convert to a list to print all elements
print(list(doubled))  # [2, 4, 6, 8]
print(list(doubled))  # bir kere uzerinden gecince doubled bitiyor
print(my_list)
# Note: `doubled` is now exhausted, so list(doubled) again would be []