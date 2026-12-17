class BMI:
    def __init__(self, name, age, weight, height):
        self.__name = name
        self.__age = age
        self.__weight = weight  # Pounds
        self.__height = height  # Inches

    # Getter methods
    def get_name(self):
        return self.__name

    def get_age(self):
        return self.__age

    def get_weight(self):
        return self.__weight

    def get_height(self):
        return self.__height

    # Calculate BMI
    def get_bmi(self):
        KILOGRAMS_PER_POUND = 0.45359237
        METERS_PER_INCH = 0.0254

        bmi = self.__weight * KILOGRAMS_PER_POUND / \
              ((self.__height * METERS_PER_INCH) *
               (self.__height * METERS_PER_INCH))

        return round(bmi * 100) / 100

    # Determine BMI status
    def get_status(self):
        bmi = self.get_bmi()

        if bmi < 18.5:
            return "Underweight"
        elif bmi < 25:
            return "Normal"
        elif bmi < 30:
            return "Overweight"
        else:
            return "Obese"