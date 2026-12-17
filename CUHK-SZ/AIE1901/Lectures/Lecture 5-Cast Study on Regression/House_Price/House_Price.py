import numpy as np
import cvxpy as cp # !pip3 install cvxpy

Feature = np.loadtxt("Feature_House_Price.csv", delimiter=",", skiprows=1)
y = np.loadtxt("Response_House_Price.csv", delimiter=",", skiprows=1)
feature_names_data = np.loadtxt("Feature_Name_House_Price.csv", delimiter=",", dtype=str, skiprows=1)



# # solve the problem \|y - X @ beta\|_2^2
n = Feature.shape[0]
X = np.hstack((np.ones((n, 1)), Feature)) # augment Feature with a column of ones for the intercept
# define the variables
beta = cp.Variable(X.shape[1])
# define the objective function
objective = cp.Minimize(cp.sum_squares(y - X @ beta))
constraints = []
prob = cp.Problem(objective, constraints)
# solve the problem
prob.solve(verbose=True)

print("Optimal beta: ", beta.value)
print("Optimal coefficients: ", beta.value[1:])

# print fitted coefficient for each of the features
for i in range(len(beta.value)): 
    print(f"Feature {feature_names_data[i-1]}: {beta.value[i]}") if i > 0 else print(f"Intercept: {beta.value[i]}")




#######################################################################################
################## Variable Selection using Mosek #####################################
import mosek # !pip3 install Mosek
print(cp.installed_solvers())

M, lam, k = 100000, 0.0001, 4
beta = cp.Variable(X.shape[1])
q = cp.Variable(X.shape[1], boolean=True)
t = cp.Variable(X.shape[1], nonneg=True)
problem2 = cp.Problem(
    cp.Minimize( cp.sum_squares(y - X @ beta) + lam * cp.sum(t)),
    [
        cp.square(beta) <= t,
        cp.sum(q) <= k,
        beta >= -M * q,
        beta <= M * q,
    ],
)
problem2.solve(solver=cp.MOSEK, verbose=True)

beta_optimal = beta.value # round to 0 if abs(beta_optimal) < 1e-4
beta_optimal[np.abs(beta_optimal) < 1e-4] = 0
# print coefficients for each of the features
for i in range(len(beta.value)):
    print(f"Feature {feature_names_data[i-1]}: {beta.value[i]}") if i > 0 else print(f"Intercept: {beta.value[i]}")
