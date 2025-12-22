# data/matrix_utils.py
import os
from typing import List, Tuple

import numpy as np
import googlemaps

from core.haversine import build_haversine_matrix

Coord = Tuple[str, float, float]  # (name/address, lat, lng)


def get_api_key() -> str:
    """
    Key okuma önceliği:
    1) Streamlit secrets (Streamlit çalışıyorsa)
    2) Environment variable (GOOGLE_MAPS_API_KEY)
    """
    # 1) Streamlit secrets
    try:
        import streamlit as st
        sec = st.secrets.get("GOOGLE_MAPS_API_KEY", "")
        sec = str(sec).strip()
        if sec:
            return sec
    except Exception:
        pass

    # 2) ENV
    env_key = os.environ.get("GOOGLE_MAPS_API_KEY", "")
    env_key = str(env_key).strip()
    if env_key:
        return env_key

    raise ValueError(
        "Google Maps API key bulunamadı. "
        ".streamlit/secrets.toml içine GOOGLE_MAPS_API_KEY ekle (önerilen) "
        "veya environment variable olarak GOOGLE_MAPS_API_KEY tanımla."
    )


def get_gmaps_client() -> googlemaps.Client:
    api_key = get_api_key()
    return googlemaps.Client(key=api_key)


def geocode_locations(locations: List[str]) -> List[Coord]:
    """
    locations: ["Kemalöz Mahallesi, Uşak, Türkiye", ...]
    return: [(location_string, lat, lng), ...]
    """
    gmaps = get_gmaps_client()
    results: List[Coord] = []

    for loc in locations:
        geocode = gmaps.geocode(loc)
        if not geocode:
            raise ValueError(f"Adres bulunamadı: {loc}")

        pos = geocode[0]["geometry"]["location"]
        results.append((loc, float(pos["lat"]), float(pos["lng"])))

    return results


def build_driving_distance_matrix(locations: List[str], block: int = 10) -> np.ndarray:
    """
    Google Distance Matrix API ile yol mesafesi (km) matrisi döndürür.
    15 lokasyon -> 225 element eder; tek istekte limit aşabileceği için blok blok istek atar.
    """
    gmaps = get_gmaps_client()
    n = len(locations)
    m = np.zeros((n, n), dtype=float)

    for i0 in range(0, n, block):
        origins = locations[i0:i0 + block]

        for j0 in range(0, n, block):
            dests = locations[j0:j0 + block]

            resp = gmaps.distance_matrix(
                origins=origins,
                destinations=dests,
                mode="driving",
                units="metric",
                language="tr",
            )

            global_status = resp.get("status")
            if global_status and global_status != "OK":
                err = resp.get("error_message", "")
                raise RuntimeError(f"Distance Matrix API status={global_status}. {err}")

            rows = resp.get("rows", [])
            if len(rows) != len(origins):
                raise RuntimeError("Distance Matrix rows uzunluğu origin blok ile uyuşmuyor.")

            for oi, row in enumerate(rows):
                elements = row.get("elements", [])
                if len(elements) != len(dests):
                    raise RuntimeError("Distance Matrix elements uzunluğu dest blok ile uyuşmuyor.")

                for dj, el in enumerate(elements):
                    ii = i0 + oi
                    jj = j0 + dj

                    if ii == jj:
                        m[ii, jj] = 0.0
                        continue

                    if el.get("status") == "OK":
                        meters = el["distance"]["value"]
                        m[ii, jj] = float(meters) / 1000.0
                    else:
                        # Yol bulunamazsa / kısıt varsa ceza
                        m[ii, jj] = 1e6

    return m


def build_distance_matrix(
    coords: List[Coord],
    prefer: str = "driving",
    fallback_to_haversine: bool = True,
) -> np.ndarray:
    """
    coords: [(name/address, lat, lng), ...]
    prefer: "driving" veya "haversine"
    return: nxn numpy array (km)

    Not:
    - driving için adres listesi gerekir (coords[i][0]).
    - driving başarısız olursa fallback_to_haversine=True ise haversine'a düşer.
    - UI'da uyarı basmaz (sessiz).
    """
    prefer = (prefer or "").strip().lower()

    if prefer == "haversine":
        return build_haversine_matrix(coords)

    locations = [c[0] for c in coords]

    try:
        return build_driving_distance_matrix(locations, block=10)
    except Exception:
        if not fallback_to_haversine:
            raise
        return build_haversine_matrix(coords)
