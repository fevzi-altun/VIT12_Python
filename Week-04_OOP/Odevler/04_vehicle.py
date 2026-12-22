class Vehicle:
    def __init__(self, make, model, year):
        self.make = make
        self.model = model
        self.year = year

    def get_info(self):
        return f"{self.year} {self.make} {self.model}"
class SUV(Vehicle):
    def __init__(self, make, model, year, four_wheel_drive):
        super().__init__(make, model, year)
        self.four_wheel_drive = four_wheel_drive

    def get_info(self):
        drive_type = "4WD" if self.four_wheel_drive else "2WD"
        return f"{super().get_info()} ({drive_type})"
class SportsCar(Vehicle):
    def __init__(self, make, model, year, max_speed):
        super().__init__(make, model, year)
        self.max_speed = max_speed

    def get_info(self):
        return f"{super().get_info()} - Top Speed: {self.max_speed} mph"
mySUV = SUV("Toyota", "RAV4", 2022, True)
mySportsCar = SportsCar("Ferrari", "488 GTB", 2021, 211)
print(mySUV.get_info())  # Output: 2022 Toyota RAV4 (4WD)
print(mySportsCar.get_info())  # Output: 2021 Ferrari 488 GTB - Top Speed: 211 mph