def calculate_sum(numbers):
    """Calculate the sum of a list of numbers."""
    total = 0
    for num in numbers:
        total += num
    return total

def calculate_average(numbers):
    """Calculate the average of a list of numbers."""
    total = calculate_sum(numbers)
    if len(numbers) == 0:
        return None
    return total / len(numbers)

def process_user_data(users):
    """Process a list of user dictionaries and return statistics."""
    ages = []
    for user in users:
        ages.append(user['age'])
    avg_age = calculate_average(ages)
    return {
        'total_users': len(users),
        'average_age': avg_age,
        'oldest_age': max(ages),
        'youngest_age': min(ages),
    }

def main():
    # Test data: list of user dictionaries
    users = [
        {'name': 'Alice', 'age': 30},
        {'name': 'Bob', 'age': 25},
        {'name': 'Charlie', 'age': 35},
        {'name': 'Diana', 'age': None},  # Intentional bug: missing age
    ]

    result = process_user_data(users)
    print(f"Result: {result}")

if __name__ == '__main__':
    main()