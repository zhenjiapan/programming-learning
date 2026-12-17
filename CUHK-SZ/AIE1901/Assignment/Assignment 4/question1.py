import numpy as np
import cvxpy as cp

X = np.loadtxt(
    "communities_crime_features.csv",
    delimiter=",",
    skiprows=1
)

y = np.loadtxt(
    "communities_crime_target.csv",
    delimiter=",",
    skiprows=1
).reshape(-1)

feature_names = np.loadtxt(
    "communities_crime_feature_names.csv",
    delimiter=",",
    dtype=str,
    skiprows=1,
    usecols=1,
)

m, n = X.shape

print("X shape:", X.shape)
print("y shape:", y.shape)
print("Number of feature names:", feature_names.size)

assert X.shape == (1994, 100)
assert y.shape == (m,)
assert feature_names.size == n

beta = cp.Variable(n)
residual = y - X @ beta
objective = cp.Minimize(cp.sum_squares(residual))

problem = cp.Problem(objective)
problem.solve()

print("Solver status:", problem.status)

if beta.value is None:
    raise RuntimeError(f"No coefficient vector returned: {problem.status}")

print("Optimal coefficients beta*:")
print(beta.value)
print(f"Optimal objective value: {problem.value:.10f}")

beta_star = beta.value
r = y - X @ beta_star

rss = r @ r
orthogonality_error = np.max(np.abs(X.T @ r))

print(f"Recomputed RSS: {rss:.10f}")
print(f"Max absolute entry of X.T @ r: {orthogonality_error:.3e}")