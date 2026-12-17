import math

class Circle:
	def __init__(self, color = 'green', filled = True, radius=1):
		self.__color = color
		self.__filled = filled
		self.__radius = radius

	def getColor(self):
		return self.__color

	def setColor(self, color):
		self.__color = color

	def isFilled(self):
		return self.__filled

	def setFilled(self, filled):
		self.__filled = filled

	def __str__(self):
		return 'color: ' + self.__color + ' and filled: ' + str(self.__filled)

	def getRadius(self):
		return self.__radius

	def setRadius(self, radius):
		self.__radius = radius

	def getArea(self):
		return self.__radius * self.__radius * math.pi

	def getDiameter(self):
		return 2 * self.__radius

	def getPerimeter(self):
		return 2 * self.__radius * math.pi

	def printCircle(self):
		print(self.__str__() + ' radius: ' + str(self.__radius))


myCircle = Circle(radius=10)
print(myCircle.getRadius())
myCircle.printCircle()