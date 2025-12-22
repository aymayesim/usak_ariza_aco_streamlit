import numpy as np


def _route_length(route: np.ndarray, dist: np.ndarray) -> float:
    # route: shape (n,)
    total = 0.0
    n = route.size
    for i in range(n - 1):
        total += dist[route[i], route[i + 1]]
    total += dist[route[-1], route[0]]
    return float(total)


def run_aco(
    distance_matrix,
    ant_count: int = 30,
    n_iterations: int = 80,
    alpha: float = 1.0,
    beta: float = 2.0,
    rho: float = 0.5,
    q: float = 100.0,
    seed: int | None = None,
    tau_min: float = 1e-6,
    tau_max: float = 1e3,
):
    """
    ACO for TSP-like routing.

    distance_matrix: nxn (km)
    returns:
      best_path (list[int]) visiting order
      best_length (float)
      best_history (list[float]) best length by iteration
    """
    dist = np.asarray(distance_matrix, dtype=float)
    n = dist.shape[0]
    if dist.shape[0] != dist.shape[1]:
        raise ValueError("distance_matrix kare (nxn) olmalı.")

    if n < 2:
        return list(range(n)), 0.0, [0.0]

    # Heuristic: 1 / dist, dist<=0 ise 0
    heuristic = np.zeros_like(dist, dtype=float)
    with np.errstate(divide="ignore", invalid="ignore"):
        inv = 1.0 / dist
    inv[~np.isfinite(inv)] = 0.0
    inv[dist <= 0] = 0.0
    heuristic = inv

    # Initial pheromone
    pheromone = np.ones((n, n), dtype=float)

    best_path = None
    best_length = float("inf")
    best_history: list[float] = []

    rng = np.random.default_rng(seed)

    nodes = np.arange(n)

    for _it in range(n_iterations):
        all_routes = []
        all_lengths = []

        for _k in range(ant_count):
            start = int(rng.integers(0, n))
            route = np.empty(n, dtype=int)
            route[0] = start

            visited = np.zeros(n, dtype=bool)
            visited[start] = True
            current = start

            for step in range(1, n):
                candidates = nodes[~visited]

                tau = pheromone[current, candidates] ** alpha
                eta = heuristic[current, candidates] ** beta
                probs = tau * eta

                s = probs.sum()
                if s <= 0 or not np.isfinite(s):
                    nxt = int(rng.choice(candidates))
                else:
                    probs = probs / s
                    nxt = int(rng.choice(candidates, p=probs))

                route[step] = nxt
                visited[nxt] = True
                current = nxt

            length = _route_length(route, dist)
            all_routes.append(route)
            all_lengths.append(length)

            if length < best_length:
                best_length = length
                best_path = route.copy()

        best_history.append(float(best_length))

        # Evaporation
        pheromone *= (1.0 - rho)

        # Deposit (pheromone update)
        for route, length in zip(all_routes, all_lengths):
            deposit = q / (length + 1e-9)

            for i in range(n - 1):
                a, b = route[i], route[i + 1]
                pheromone[a, b] += deposit
                pheromone[b, a] += deposit

            a, b = route[-1], route[0]
            pheromone[a, b] += deposit
            pheromone[b, a] += deposit

        # Clamp pheromone for stability
        np.clip(pheromone, tau_min, tau_max, out=pheromone)

    return best_path.tolist(), float(best_length), best_history
