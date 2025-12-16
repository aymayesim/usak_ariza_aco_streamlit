import numpy as np

def _route_length(route, dist):
    total = 0.0
    for i in range(len(route) - 1):
        total += dist[route[i], route[i+1]]
    total += dist[route[-1], route[0]]
    return total

def run_aco(distance_matrix, ant_count=30, n_iterations=80, alpha=1.0, beta=2.0, rho=0.5, q=100):
    """
    distance_matrix: nxn (km)
    returns:
      best_path (list of indices, visiting order)
      best_length (float)
      best_history (list of best lengths by iteration)
    """
    dist = np.array(distance_matrix, dtype=float)
    n = dist.shape[0]

    # Sıfır bölme olmasın diye (i=j) hariç
    heuristic = np.zeros_like(dist)
    for i in range(n):
        for j in range(n):
            if i != j and dist[i, j] > 0:
                heuristic[i, j] = 1.0 / dist[i, j]

    pheromone = np.ones((n, n), dtype=float)

    best_path = None
    best_length = float("inf")
    best_history = []

    rng = np.random.default_rng()

    for _it in range(n_iterations):
        all_routes = []
        all_lengths = []

        for _k in range(ant_count):
            start = int(rng.integers(0, n))
            visited = [start]
            current = start

            for _step in range(n - 1):
                candidates = [c for c in range(n) if c not in visited]

                probs = []
                for nxt in candidates:
                    tau = pheromone[current, nxt] ** alpha
                    eta = heuristic[current, nxt] ** beta
                    probs.append(tau * eta)

                probs = np.array(probs, dtype=float)
                s = probs.sum()
                if s == 0:
                    nxt = int(rng.choice(candidates))
                else:
                    probs = probs / s
                    nxt = int(rng.choice(candidates, p=probs))

                visited.append(nxt)
                current = nxt

            length = _route_length(visited, dist)
            all_routes.append(visited)
            all_lengths.append(length)

            if length < best_length:
                best_length = length
                best_path = visited

        best_history.append(best_length)

        # Buharlaşma
        pheromone *= (1.0 - rho)

        # Feromon güncelleme
        for route, length in zip(all_routes, all_lengths):
            deposit = q / (length + 1e-9)
            for i in range(n - 1):
                a, b = route[i], route[i+1]
                pheromone[a, b] += deposit
                pheromone[b, a] += deposit
            # dönüş kenarı
            a, b = route[-1], route[0]
            pheromone[a, b] += deposit
            pheromone[b, a] += deposit

    return best_path, float(best_length), best_history
