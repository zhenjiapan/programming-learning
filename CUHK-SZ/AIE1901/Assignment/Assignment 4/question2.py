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

M = 0.4
max_features = 4

beta = cp.Variable(n)
q = cp.Variable(n, boolean=True)

constraints = [
    cp.sum(q) <= max_features,
    beta >= -M * q,
    beta <= M * q,
]

lambda_reg = 5.0
t = cp.Variable(n)

constraints.append(cp.square(beta) <= t)

rss_expression = cp.sum_squares(y - X @ beta)
regularization = lambda_reg * cp.sum(t)

objective = cp.Minimize(rss_expression + regularization)
problem = cp.Problem(objective, constraints)

print("DCP compliant:", problem.is_dcp())
print("Mixed-integer:", problem.is_mixed_integer())

problem.solve(solver=cp.MOSEK, verbose=True)

print("\nSolver status:", problem.status)

if problem.status != cp.OPTIMAL or beta.value is None:
    raise RuntimeError(f"MOSEK did not report an optimal solution: {problem.status}")

beta_star = beta.value
residual = y - X @ beta_star

rss = residual @ residual
penalty = lambda_reg * (beta_star @ beta_star)

selected = np.flatnonzero(np.abs(beta_star) > 1e-6)

print(f"Number of nonzero coefficients: {selected.size}")
print("Selected features and coefficients:")
for i in selected:
    print(f"  {i:3d}  {feature_names[i]:30s}  {beta_star[i]:+.8f}")

print(f"RSS: {rss:.10f}")
print(f"L2 penalty: {penalty:.10f}")
print(f"Regularized objective (RSS + penalty): {rss + penalty:.10f}")
print(f"MOSEK objective: {problem.value:.10f}")
print(f"RSS increase vs Question 1: {rss - 33.1131097642:.10f}")