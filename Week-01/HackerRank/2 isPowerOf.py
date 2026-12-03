import time

def is_power_of(n: int, b: int) -> bool:
    if n < 1 or b <= 1:
        return False
    while n % b == 0:
        n //= b
    return n == 1

#bitwise kontrolle daha kisa bir cozum
def is_power_of_two_bitwise(n: int) -> bool:
  return n > 0 and (n & (n - 1)) == 0


number = 2**110

start = time.perf_counter()
result = is_power_of(number,2)

total = sum(range(1_000_000))
end = time.perf_counter()
elapsed = end - start
if result:
    print(f"Super!. The number {number} is  a power of 2")
else:
    print(f"Sorry.. the number {number} is not a power of 2")
print(f"Geçen süre: {elapsed:.6f} saniye")
print(f"Geçen süre: {elapsed * 1000:.2f} ms")


# bitwise method
start = time.perf_counter()
result = (is_power_of_two_bitwise(number))

end = time.perf_counter()
elapsed = end - start
if result:
    print(f"Super!. The number {number} is  a power of 2")
else:
    print(f"Sorry.. the number {number} is not a power of 2")

print(f"Geçen süre: {elapsed:.6f} saniye")
print(f"Geçen süre: {elapsed * 1000:.2f} ms")
