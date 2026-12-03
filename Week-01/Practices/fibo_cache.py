from functools import cache


@cache
def fibonacci(n):
    if n < 2:
        return n
    return fibonacci(n - 1) + fibonacci(n - 2)


print(fibonacci(10))  # 55
print(fibonacci(35))  # Önbellek sayesinde anında hesaplanır: 9227465
print(fibonacci.cache_info())