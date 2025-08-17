def calculate_bmi(weight_kg, height_m):
    """Calculate BMI using weight (kg) and height (m)"""
    try:
        bmi = weight_kg / (height_m ** 2)
        return round(bmi, 1)
    except ZeroDivisionError:
        return None

def classify_bmi(bmi):
    """Classify BMI into categories"""
    if bmi is None:
        return "Invalid input"
    elif bmi < 18.5:
        return "Underweight"
    elif 18.5 <= bmi < 25:
        return "Normal weight"
    elif 25 <= bmi < 30:
        return "Overweight"
    else:
        return "Obese"

def get_valid_input(prompt, input_type=float, min_val=0, max_val=300):
    """Get and validate user input"""
    while True:
        try:
            value = input_type(input(prompt))
            if min_val <= value <= max_val:
                return value
            print(f"Please enter a value between {min_val} and {max_val}")
        except ValueError:
            print("Invalid input. Please enter a number.")

def main():
    print("BMI Calculator")
    print("--------------")
    
    weight = get_valid_input("Enter your weight in kg: ", min_val=30, max_val=300)
    height = get_valid_input("Enter your height in meters: ", min_val=1.0, max_val=2.5)
    
    bmi = calculate_bmi(weight, height)
    category = classify_bmi(bmi)
    
    print(f"\nYour BMI is: {bmi}")
    print(f"Category: {category}")

if __name__ == "__main__":
    main()