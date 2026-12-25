import math
# C = 2 + 1i    (2 1)
# D = 5 + 6i    (5 6)
class Complex(object):
    def __init__(self, real, imaginary):
        self.real = real
        self.imaginary = imaginary
    def __add__(self, no):
        # C + D  = (2+5) + (1+6)i
        return Complex(self.real + no.real, self.imaginary + no.imaginary)
    def __sub__(self, no):
        # C - D  = (2-5) + (1-6)i
        return Complex(self.real - no.real, self.imaginary - no.imaginary)
    def __mul__(self, no):
        # C * D  = (2*5 - 1*6) + (2*6 + 1*5)i = (10-6) + (12+5)i
        real = self.real * no.real - self.imaginary * no.imaginary
        imaginary = self.real * no.imaginary + self.imaginary * no.real
        return Complex(real, imaginary)

    def __truediv__(self, no):
        #C / D  = (2+1i)(5-6i) / 5^2 + 6^2 
        denom = no.real ** 2 + no.imaginary ** 2
        real = (self.real * no.real + self.imaginary * no.imaginary) / denom
        imaginary = (self.imaginary * no.real - self.real * no.imaginary) / denom
        return Complex(real, imaginary)

    def mod(self):
        #mod(C) = sqrt(2**2 + 1**2)
        return Complex(math.sqrt(self.real ** 2 + self.imaginary ** 2), 0)

    def __str__(self):
        
        if self.imaginary == 0:
            result = "%.2f+0.00i" % (self.real)
        elif self.real == 0:
            if self.imaginary >= 0:
                result = "0.00+%.2fi" % (self.imaginary)
            else:
                result = "0.00-%.2fi" % (abs(self.imaginary))
        elif self.imaginary > 0:
            result = "%.2f+%.2fi" % (self.real, self.imaginary)
        else:
            result = "%.2f-%.2fi" % (self.real, abs(self.imaginary))
        return result

if __name__ == '__main__':
    c = map(float, input("Enter complex number C (real imaginary): ").split())
    d = map(float, input("Enter complex number D (real imaginary): ").split())
    x = Complex(*c)
    y = Complex(*d)
    print(*map(str, [x+y, x-y, x*y, x/y, x.mod(), y.mod()]), sep='\n')