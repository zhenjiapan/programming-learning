class Stock:
	def __init__(self, symbol, name, previousClosingPrice, currentPrice):
		self.__symbol = symbol
		self.__name = name
		self.__previousClosingPrice = previousClosingPrice
		self.__currentPrice = currentPrice

	def getName(self):
		return self.__name

	def getSymbol(self):
		return self.__symbol

	def getPreviousPrice(self):
		return self.__previousClosingPrice

	def setPreviousPrice(self, price):
		self.__previousClosingPrice = price

	def getCurrentPrice(self):
		return self.__currentPrice

	def setCurrentPrice(self, price):
		self.__currentPrice = price

	def getChangePercent(self):
		return (self.__currentPrice - self.__previousClosingPrice) / self.__previousClosingPrice

mystock = Stock('00001', 'AIE10001', 100.5, 121.3)

print(mystock.getName())
print(mystock.getSymbol())
print(mystock.getPreviousPrice())
print(mystock.getCurrentPrice())

mystock.setCurrentPrice(122.3)
print(mystock.getCurrentPrice())

print(mystock.getChangePercent())