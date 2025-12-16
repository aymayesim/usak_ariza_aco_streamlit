import matplotlib.pyplot as plt
import pydeck as pdk

def plot_convergence(best_history):
    fig = plt.figure()
    plt.plot(best_history)
    plt.title("İterasyonlara Göre En İyi Mesafe (Yakınsama)")
    plt.xlabel("İterasyon")
    plt.ylabel("En iyi toplam mesafe (km)")
    plt.grid(True)
    return fig

def make_route_deck(coords, best_path):
    """
    coords: [(name, lat, lon), ...]
    best_path: [idx, idx, ...]
    """
    path = []
    for idx in best_path:
        _, lat, lon = coords[idx]
        path.append([lon, lat])  # pydeck: [lng, lat]
    # turu kapat
    first = best_path[0]
    _, lat0, lon0 = coords[first]
    path.append([lon0, lat0])

    layer = pdk.Layer(
        "PathLayer",
        data=[{"path": path}],
        get_path="path",
        get_width=6
    )

    points = [{"name": name, "lat": lat, "lon": lon} for (name, lat, lon) in coords]
    scatter = pdk.Layer(
        "ScatterplotLayer",
    data=points,
    get_position="[lon, lat]",
    get_radius=90,
    get_fill_color=[0, 102, 204],   #  mavi noktalar
    get_line_color=[255, 255, 255], #  beyaz kenarlık
    line_width_min_pixels=2
    )

    view = pdk.ViewState(
        latitude=coords[0][1],
        longitude=coords[0][2],
        zoom=12
    )

    return pdk.Deck(layers=[layer, scatter], initial_view_state=view, tooltip={"text": "{name}"})
