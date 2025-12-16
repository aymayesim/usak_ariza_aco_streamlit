import math
import numpy as np

def haversine_km(lat1, lon1, lat2, lon2) -> float:
    R = 6371.0
    phi1, phi2 = math.radians(lat1), math.radians(lat2)
    dphi = math.radians(lat2 - lat1)
    dlmb = math.radians(lon2 - lon1)

    a = math.sin(dphi/2)**2 + math.cos(phi1) * math.cos(phi2) * math.sin(dlmb/2)**2
    c = 2 * math.atan2(math.sqrt(a), math.sqrt(1-a))
    return R * c

def build_haversine_matrix(coords):
    """
    coords: [(name, lat, lon), ...]
    return: nxn numpy array (km)
    """
    n = len(coords)
    m = np.zeros((n, n), dtype=float)
    for i in range(n):
        for j in range(n):
            if i == j:
                m[i, j] = 0.0
            else:
                _, lat1, lon1 = coords[i]
                _, lat2, lon2 = coords[j]
                m[i, j] = haversine_km(lat1, lon1, lat2, lon2)
    return m
