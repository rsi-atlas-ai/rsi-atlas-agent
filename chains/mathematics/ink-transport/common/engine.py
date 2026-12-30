"""Deterministic closed-loop evaluation. Only plain JSON crosses the policy boundary."""
import math
import numpy as np

CAP = 1800
TOL = np.array([3e-9, 2e-8])
FEATURES = ("step", "eps", "primal", "tangent", "ratio", "cosine", "peak", "phase")


def finite(x):
    return type(x) in (int, float) and abs(x) <= 1e12 and math.isfinite(x)


def validate(policy):
    if type(policy) is not list or not 1 <= len(policy) <= 48:
        raise ValueError("expected 1..48 ordered rules")
    for i, row in enumerate(policy):
        if type(row) is not dict or set(row) != {"if", "update"}:
            raise ValueError("invalid rule")
        cond, ctrl = row["if"], row["update"]
        if type(cond) is not list or len(cond) > 8 or (not cond) != (i == len(policy)-1):
            raise ValueError("only final rule must be unconditional")
        for test in cond:
            if (type(test) is not list or len(test) != 3 or test[0] not in FEATURES
                    or test[1] not in ("<", ">=") or not finite(test[2])):
                raise ValueError("invalid condition")
        if (type(ctrl) is not list or len(ctrl) != 3 or not all(finite(v) for v in ctrl)
                or not (0 < ctrl[0] <= 4 and -1 <= ctrl[1] <= 1 and -2 <= ctrl[2] <= 2)):
            raise ValueError("invalid update")


def choose(policy, features):
    for rule in policy:
        if all((features[k] < bound) == (op == "<") for k, op, bound in rule["if"]):
            return rule["update"]
    raise ValueError("no default")


def problem(case):
    grid = np.indices((8, 8)).reshape(2, -1).T / 7
    d = grid[:, None] - grid[None, :]
    K = np.exp(-(d*d @ np.array(case["metric"])) / case["eps"])
    a, b = (np.array(case[key], float) + case["floor"] for key in ("a", "b"))
    a, b = a/a.sum(), b/b.sum()
    # Directional log reweightings, differentiated through mass normalization.
    modes = np.array(case["modes"], dtype=float).reshape(-1, 2, 64)
    sa, sb = modes[:, 0], modes[:, 1]
    return K, a, b, sa - (sa @ a)[:, None], sb - (sb @ b)[:, None]


def sweep(problem_data, x):
    K, a, b, da, db = problem_data
    v = np.exp(x[0])
    kv = K @ v
    u = a / kv
    du = da - ((x[1:] * v) @ K.T) / kv
    col = (u @ K) * v
    dc = (du * u) @ K * v + col * x[1:]
    primal = np.max(np.abs(col / b - 1))
    tangent = np.max(np.abs(dc / b - db), initial=0.)
    f = np.empty_like(x)
    f[0] = np.log(b / col)
    f[1:] = db - dc / col
    return f - f.mean(axis=1, keepdims=True), primal, tangent


def solve(case, policy):
    data = problem(case)
    x = np.zeros((1 + len(case["modes"]), 64))
    dx, prev = np.zeros_like(x), np.zeros_like(x)
    old = 0.
    with np.errstate(over="raise", invalid="raise", divide="raise"):
        for step in range(1, CAP + 1):
            residual, p, t = sweep(data, x)
            if p <= TOL[0] and t <= TOL[1]:
                return step, float(p), float(t)
            norm = math.sqrt(residual.ravel() @ residual.ravel())
            cosine = (residual.ravel() @ prev.ravel()) / (norm * old) if old and norm else 0.
            state = dict(step=step, eps=case["eps"], primal=p, tangent=t,
                         ratio=norm / old if old else 1., cosine=cosine,
                         peak=np.abs(x).max(), phase=(step-1) % 8)
            w, m, h = choose(policy, state)
            dx = w*residual + m*dx + h*(residual - prev)
            x += dx
            x -= x.mean(axis=1, keepdims=True)
            if not np.isfinite(x).all() or np.abs(x).max() > 1e4 or np.abs(x[0]).max() > 250:
                raise ValueError("unstable iterate")
            prev, old = residual, norm
    raise ValueError("work budget exceeded")


def measure(cases, policy):
    validate(policy)
    rows = [solve(c, policy) for c in cases]
    width = 3
    times = sorted(r[0] for r in rows)
    cost = sum(math.comb(i,width-1)*v for i,v in enumerate(times)) / math.comb(len(rows),width)
    return dict(work=cost, sweeps=[r[0] for r in rows],
                marginal=max(r[1] for r in rows), tangent=max(r[2] for r in rows))
