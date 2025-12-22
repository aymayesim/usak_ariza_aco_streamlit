# core/haversine.py
import math
from typing import List, Tuple

import numpy as np

Coord = Tuple[str, float, float]  # (name, lat, lon)


def haversine_km(lat1: float, lon1: float, lat2: float, lon2: float) -> float:
    """
    İki koordinasyon arasındaki kuş uçuşu mesafeyi (km) hesaplar.
    """
    R = 6371.0  # Dünya yarıçapı (km)

    phi1 = math.radians(lat1)
    phi2 = math.radians(lat2)
    dphi = math.radians(lat2 - lat1)
    dlambda = math.radians(lon2 - lon1)

    a = (
        math.sin(dphi / 2) ** 2
        + math.cos(phi1) * math.cos(phi2) * math.sin(dlambda / 2) ** 2
    )
    c = 2 * math.atan2(math.sqrt(a), math.sqrt(1 - a))

    return R * c


def build_haversine_matrix(coords: List[Coord]) -> np.ndarray:
    """
    coords: [(name, lat, lon), ...]
    return: nxn numpy array (km)
    """
    n = len(coords)
    m = np.zeros((n, n), dtype=float)

    for i in range(n):
        _, lat1, lon1 = coords[i]
        for j in range(i + 1, n):
            _, lat2, lon2 = coords[j]
            d = haversine_km(lat1, lon1, lat2, lon2)
            m[i, j] = d
            m[j, i] = d  # simetrik

    return m
