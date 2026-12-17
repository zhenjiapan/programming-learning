from GeometricObject import GeometricObject
import math

class Circle(GeometricObject):
	def __init__(self, radius=1):
		super().__init__()
		self.__radius = radius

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

	def __str__(self):
		return super().__str__() + ' radius: ' + str(self.__radius)

	def printCircle2(self):
		print(self.__str__())

if __name__ == '__main__':
	myCircle = Circle(1.5)
	print (myCircle)
	myCircle.printCircle()
	myCircle.printCircle2()

	print(myCircle.getColor())
	print(myCircle.isFilled())

	print('A circle', myCircle)
	print('The radius is', myCircle.getRadius())
	print('The area is', myCircle.getArea())
	print('The diameter is', myCircle.getDiameter())

