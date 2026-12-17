import numpy as np
import cvxpy as cp # !pip install cvxpy

x = np.loadtxt("before_CP.csv", delimiter=",", skiprows=1)
y = np.loadtxt("after_CP.csv", delimiter=",", skiprows=1)

# # plot the data
import matplotlib.pyplot as plt
plt.scatter(x, y)
plt.xlabel("Before CP")
plt.ylabel("After CP")
plt.show()

# use cvxcp to fit regression model
n = x.shape[0]
# define the variables
w = cp.Variable()
w0 = cp.Variable()
# define the objective function
objective = cp.Minimize(cp.sum_squares(y - w * x - w0))
constraints = []
prob = cp.Problem(objective, constraints)
# solve the problem
prob.solve(verbose=True)

print("Optimal w: ", w.value)
print("Optimal w0: ", w0.value)

# plot the fitted line
import matplotlib.pyplot as plt
plt.scatter(x, y, label="Data")
plt.plot(x, w.value * x + w0.value, color='red', label="Fitted line")
plt.xlabel("Before CP")
plt.ylabel("After CP")
plt.legend()
plt.show()