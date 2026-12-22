class rectangle:
    def __init__(self, width, height):
        self.width = width
        self.height = height

    def area(self):
        return self.width * self.height

    def perimeter(self):
        return 2 * (self.width + self.height)
my_rectangle = rectangle(5, 10)
print("Dikdörtgenin Alanı:", my_rectangle.area()) 
print("Dikdörtgenin Çevresi:", my_rectangle.perimeter())

