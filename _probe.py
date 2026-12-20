import numpy as np
from fpylll import LLL, IntegerMatrix

# Generating set of the q-ary lattice {v in Z^msub : v = A y mod q}:
# the n columns of A (as rows of A^T) together with q*Z^msub.
rng = np.random.default_rng(0)
n, msub, q = 3, 8, 101
A = rng.integers(0, q, size=(msub, n))
gen = np.vstack([A.T, q * np.eye(msub, dtype=np.int64)])
print("generating set:", gen.shape)

B = IntegerMatrix.from_matrix([[int(x) for x in row] for row in gen])
LLL.reduction(B)
rows = [[B[i][j] for j in range(B.ncols)] for i in range(B.nrows)]
zero = [i for i, r in enumerate(rows) if not any(r)]
print("nrows after LLL:", B.nrows, "zero rows at:", zero)
print("expected rank:", msub)
print("first nonzero row:", rows[len(zero)])
