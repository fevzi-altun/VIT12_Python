import math

def find_primes_in_range(start: int, end: int, include_bounds: bool = True) -> list[int]:
    """
    Returns a list of prime numbers between two given numbers.

    Args:
        start: Lower bound.
        end: Upper bound.
        include_bounds: If True, includes the start and end numbers in the check;
                        if False, checks only the numbers strictly between them.
    """
    # Swap bounds if the starting value is greater than the ending value
    if start > end:
        start, end = end, start

    # Exclude boundaries when requested
    if not include_bounds:
        start += 1
        end -= 1

    primes = []

    # Start from max(2, start) since 2 is the smallest prime number
    for num in range(max(2, start), end + 1):
        is_prime = True
        limit = math.isqrt(num)  # Only need to check divisors up to the integer square root
        for divisor in range(2, limit + 1):
            if num % divisor == 0:
                is_prime = False
                break
        if is_prime:
            primes.append(num)

    return primes

# Example usages:
print(find_primes_in_range(10, 30))  # [11, 13, 17, 19, 23, 29]
print(find_primes_in_range(10, 30, include_bounds=False))  # [11, 13, 17, 19, 23, 29]
print(find_primes_in_range(25, 5))   # [5, 7, 11, 13, 17, 19, 23]