terim_sayisi = int(input("kac teríme kadar istýorsun?"))
fibonacci_series = []
first = 0
second= 1
for _ in range(terim_sayisi):
    fibonacci_series.append(first)
    last = first + second
    first = second
    second = last
print(f"The first {terim_sayisi} elements of fibonacci series are: {fibonacci_series}")
