import streamlit as st

from config import (
    DEFAULT_ANT_COUNT, DEFAULT_ITERATIONS, DEFAULT_ALPHA,
    DEFAULT_BETA, DEFAULT_RHO, DEFAULT_Q
)

from data.coordinates import USAK_LOCATIONS
from data.matrix_utils import geocode_locations, build_distance_matrix
from core.ant_algorithm import run_aco
from visual.plotting import plot_convergence, make_route_deck

st.set_page_config(page_title="Uşak Arıza Rota Optimizasyonu (ACO)", layout="wide")

st.title("Uşak Elektrik Arıza Rota Optimizasyonu (ACO)")
st.write(
    "Tek bir teknik ekibin, Uşak ilindeki 15 lokasyonu **minimum sürede / minimum mesafede** gezmesi için "
    "Karınca Kolonisi Algoritması (ACO) ile yaklaşık en iyi tur hesaplanır."
)

# Cache versiyonu: key/proje değişince bunu artır
CACHE_VERSION = "v1"

# Sidebar
st.sidebar.header("ACO Parametreleri")
ant_count = st.sidebar.slider("Karınca Sayısı", 5, 100, DEFAULT_ANT_COUNT)
iterations = st.sidebar.slider("İterasyon Sayısı", 10, 300, DEFAULT_ITERATIONS)
alpha = st.sidebar.slider("Alpha (feromon etkisi)", 0.1, 5.0, float(DEFAULT_ALPHA))
beta = st.sidebar.slider("Beta (sezgisel bilgi etkisi)", 0.1, 5.0, float(DEFAULT_BETA))
rho = st.sidebar.slider("Rho (buharlaşma oranı)", 0.1, 1.0, float(DEFAULT_RHO))

matrix_type = st.sidebar.selectbox(
    "Mesafe Türü",
    ["driving (yol mesafesi - Google)", "haversine (kuş uçuşu)"],
    index=0
)

st.sidebar.info("Parametreleri ayarla → 'Rotayı Hesapla' butonuna bas.")

st.subheader("Lokasyonlar (15 adet)")
st.write(USAK_LOCATIONS)

@st.cache_data(show_spinner=False)
def cached_geocode(locations, _v=CACHE_VERSION):
    return geocode_locations(locations)

@st.cache_data(show_spinner=False)
def cached_distance_matrix(coords_key, prefer, _v=CACHE_VERSION):
    return build_distance_matrix(coords_key, prefer=prefer)

if st.button("Rotayı Hesapla"):
    prefer = "driving" if matrix_type.startswith("driving") else "haversine"

    spinner_text = (
        "Google Maps API'den koordinatlar alınıyor..."
        if prefer == "driving"
        else "Koordinatlar/mesafeler hazırlanıyor..."
    )

    with st.spinner(spinner_text):
        coords = cached_geocode(USAK_LOCATIONS)

    st.success("Koordinatlar alındı!")
    st.write("İlk 3 koordinat örneği:", coords[:3])

    # Cache için hashlenebilir anahtar
    coords_key = tuple((name, float(lat), float(lng)) for name, lat, lng in coords)

    with st.spinner("Mesafe matrisi oluşturuluyor..."):
        dist_matrix = cached_distance_matrix(coords_key, prefer=prefer)

    st.success("Mesafe matrisi hazır!")

    with st.spinner("ACO çalıştırılıyor..."):
        best_path, best_length, best_history = run_aco(
            dist_matrix,
            ant_count=ant_count,
            n_iterations=iterations,
            alpha=alpha,
            beta=beta,
            rho=rho,
            q=DEFAULT_Q
        )

    st.success("Rota hesaplandı!")

    st.subheader("En İyi Rota Sırası")
    route_names = [coords[i][0] for i in best_path]
    for name in route_names:
        st.write("- ", name)

    st.subheader(f"En İyi Toplam Mesafe: **{best_length:.2f} km** ({prefer})")

    col1, col2 = st.columns(2)

    with col1:
        st.subheader("Harita Üzerinde Rota")
        deck = make_route_deck(coords, best_path)
        st.pydeck_chart(deck)

    with col2:
        st.subheader("Yakınsama Grafiği")
        fig = plot_convergence(best_history)
        st.pyplot(fig)
