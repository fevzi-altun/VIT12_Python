def is_power_of(n: int, b: int) -> bool:
    if n < 1 or b <= 1:
        return False
    while n % b == 0:
        n //= b
        print(n)
    return n == 1
print(is_power_of(4444448,2))