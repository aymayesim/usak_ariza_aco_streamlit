import os
import numpy as np
import googlemaps

from core.haversine import build_haversine_matrix



def get_api_key_from_secrets_or_env():
    # 1) ENV (öncelik)
    env_key = os.environ.get("GOOGLE_MAPS_API_KEY", "")
    if isinstance(env_key, str) and env_key.strip():
        return env_key.strip()

    # 2) Streamlit secrets (ikincil)
    try:
        import streamlit as st
        sec = st.secrets.get("GOOGLE_MAPS_API_KEY", "")
        sec = str(sec).strip()
        if sec:
            return sec
    except Exception:
        pass

    return None


def get_gmaps_client():
    print("DEBUG_ENV_LEN:", len(os.environ.get("GOOGLE_MAPS_API_KEY", "")))

    api_key = get_api_key_from_secrets_or_env()
    if not api_key:
        raise ValueError("Google Maps API key bulunamadı. .streamlit/secrets.toml içine eklemelisin.")
    return googlemaps.Client(key=api_key)

def geocode_locations(locations):
    """
    locations: ["Kemalöz Mahallesi, Uşak, Türkiye", ...]
    return: [(name, lat, lon), ...]
    """
    gmaps = get_gmaps_client()
    results = []

    for loc in locations:
        geocode = gmaps.geocode(loc)
        if not geocode:
            raise ValueError(f"Adres bulunamadı: {loc}")
        pos = geocode[0]["geometry"]["location"]
        results.append((loc, float(pos["lat"]), float(pos["lng"])))

    return results

def build_driving_distance_matrix(locations):
    """
    Google Maps Distance Matrix API ile yol mesafesi (km) matrisi döndürür.
    locations: adres string listesi
    return: nxn numpy array (km)
    """
    gmaps = get_gmaps_client()
    n = len(locations)
    m = np.zeros((n, n), dtype=float)

    # Google API limitleri için tek seferde matrix isteği:
    resp = gmaps.distance_matrix(
        origins=locations,
        destinations=locations,
        mode="driving",
        units="metric",
        language="tr"
    )

    rows = resp.get("rows", [])
    if len(rows) != n:
        raise ValueError("Distance Matrix yanıtı beklenmedik geldi.")

    for i in range(n):
        elements = rows[i].get("elements", [])
        if len(elements) != n:
            raise ValueError("Distance Matrix eleman sayısı beklenmedik.")
        for j in range(n):
            if i == j:
                m[i, j] = 0.0
            else:
                el = elements[j]
                status = el.get("status")
                if status != "OK":
                    # bazı çiftlerde yol bulunamazsa büyük ceza ver
                    m[i, j] = 1e6
                else:
                    meters = el["distance"]["value"]
                    m[i, j] = meters / 1000.0
    return m

def build_distance_matrix(coords, prefer="driving"):
    """
    coords: [(name, lat, lon), ...]
    prefer: "driving" veya "haversine"
    return: nxn numpy array
    """
    if prefer == "haversine":
        return build_haversine_matrix(coords)
    # driving matrix için elimizde "adres listesi" de gerekiyor:
    locations = [c[0] for c in coords]
    try:
        return build_driving_distance_matrix(locations)
    except Exception:
        # fallback: haversine
        return build_haversine_matrix(coords)
