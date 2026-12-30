import itertools

import numpy as np


def profile(obs, columns):
    rank = np.argsort(columns)
    w = obs["width"]
    p = obs["indptr"]
    items = [
        set((rank[obs["indices"][a:b]] // obs["sector"]).tolist())
        for a, b in itertools.pairwise(p)
    ]
    lengths = np.diff(p).tolist()

    def work(rows):
        total = 0.0
        for start in range(0, len(rows), w):
            slab = rows[start : start + w]
            total += w * max(lengths[j] for j in slab) + obs["price"] * len(
                set().union(*(items[j] for j in slab))
            )
        return total

    by_size = sorted(range(len(items)), key=lambda i: -lengths[i])
    choices = [by_size]
    for penalty in (1.0, 4.0):
        pool = set(by_size)
        order = []
        for idx in by_size:
            if idx not in pool:
                continue
            pool.remove(idx)
            order.append(idx)
            cover = items[idx].copy()
            for _ in range(min(w - 1, len(pool))):

                def score(t, idx=idx, penalty=penalty, cover=cover):
                    return (
                        abs(lengths[t] - lengths[idx])
                        - penalty * len(items[t] & cover),
                        t,
                    )

                nxt = min(pool, key=score)
                pool.remove(nxt)
                cover.update(items[nxt])
                order.append(nxt)
        choices.append(order)
    centers = [np.mean(list(ix)) if ix else -1.0 for ix in items]
    choices.append(sorted(by_size, key=lambda i: (lengths[i] // 3, centers[i])))
    rows = min(choices, key=work)
    return work(rows), rows, columns


def estimate(obs, model):
    _, rows, columns = profile(obs, list(range(obs["cols"])))
    return [rows, columns]


def fit(rows):
    """Parameter-free starter. No validation labels are used for estimation."""
    return {}
