from grade_service import add_grade
from average_service import calculate_average

grades = []

for i in range(3):
    while True:
        try:
            grade = float(input("Enter grade: "))

            if 0 <= grade <= 20:
                add_grade(grades, grade)
                break

            print("Enter a number between 0 and 20.")

        except ValueError:
            print("Invalid input. Please enter a number.")

average = calculate_average(grades)

print("Grades:", grades)
print(f"Average: {average:.2f}")