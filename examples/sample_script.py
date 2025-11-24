import math
import random

def calculate_stats(numbers):
    avg = sum(numbers) / len(numbers)
    variance = sum((x - avg) ** 2 for x in numbers) / len(numbers)
    std_dev = math.sqrt(variance)
    return avg, std_dev

data = [random.randint(1, 100) for _ in range(10)]
print(f"Data: {data}")

avg, std = calculate_stats(data)
print(f"Average: {avg:.2f}")
print(f"Std Dev: {std:.2f}")
