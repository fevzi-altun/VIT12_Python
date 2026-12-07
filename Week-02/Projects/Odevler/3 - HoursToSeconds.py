def hours_to_seconds(hours: float) -> float:
    """
    Converts hours into seconds.
    Args:
        hours: Number of hours to convert.
    Returns:
        Equivalent number of seconds.
    Raises:
        ValueError: If hours is negative.
    """
    # Validate that the input is not negative
    if hours < 0:
        raise ValueError("Hours cannot be negative.")
    # 1 hour = 60 minutes * 60 seconds = 3600 seconds
    return hours * 3600

# Example usages:
print(hours_to_seconds(1))    # 3600
print(hours_to_seconds(2.5))  # 9000.0
print(hours_to_seconds(0))    # 0
print(hours_to_seconds(-1.5))    # warning