class Rectangle:
	def __init__(self, width=1, height=2):
		self.__width = width
		self.__height = height

	def getArea(self):
		return self.__width * self.__height

	def getPerimeter(self):
		return 2*(self.__width+self.__height)

rec1 = Rectangle()
rec2 = Rectangle(2, 4)
print(rec1.getArea())
print(rec1.getPerimeter())
print(rec2.getArea())
print(rec2.getPerimeter())