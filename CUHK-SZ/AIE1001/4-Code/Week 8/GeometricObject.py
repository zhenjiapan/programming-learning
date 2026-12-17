import math
from unicodedata import name

class GeometricObject:
	def __init__(self, color = 'green', filled = True):
		self.__color = color
		self.__filled = filled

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


# these are top-level codes
# to prevent printing, use if __name__ == '__main__': to wrap the top-level codes
# When a file runs directly, __name__ is "__main__".
# When a file is imported, __name__ is its module name (e.g., "GeometricObject").

if __name__ == '__main__':
	myGeo = GeometricObject('blue', False)
	print(myGeo)

	a = str(myGeo)
	print(a)

	myGeo.setFilled(True)
	print(myGeo.getColor())
	print(myGeo.isFilled())
	print(myGeo.__str__())
	print(myGeo)

	print(myGeo._GeometricObject__color)