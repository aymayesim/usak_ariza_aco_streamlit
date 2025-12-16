# Uşak Elektrik Arıza Rota Optimizasyonu (ACO)

## Proje Özeti
Bu projede, Uşak ilinde aynı anda arıza bildirimi gelen **15 farklı lokasyonun** tek bir teknik ekip tarafından **minimum toplam yol mesafesi / minimum sürede** gezilmesi amaçlanmıştır.  
Çözüm için **Karınca Kolonisi Optimizasyonu (Ant Colony Optimization - ACO)** algoritması uygulanmış ve sonuçlar **Streamlit** arayüzü üzerinden görselleştirilmiştir.

## Kullanılan Teknolojiler
- Python 3.12+
- Streamlit (Web arayüzü)
- Google Maps API (Geocoding ve Distance Matrix – driving distance)
- NumPy
- Matplotlib
- PyDeck (harita görselleştirme)

## Klasör Yapısı
- `main.py` : Streamlit ana uygulama dosyası  
- `config.py` : Varsayılan ACO parametreleri  
- `data/coordinates.py` : Uşak iline ait 15 lokasyon listesi  
- `data/matrix_utils.py` : Google Maps API ile koordinat ve mesafe matrisi oluşturma  
- `core/ant_algorithm.py` : Karınca Kolonisi Algoritması (ACO)  
- `visual/plotting.py` : Harita ve yakınsama grafiği çizimleri  
- `.streamlit/secrets.toml` veya `.env` : Google Maps API anahtarı  
- `figure/` : Çıktı görselleri (opsiyonel)

## Kurulum

### 1) Projeyi klonla
```bash
git clone <repo_link>
cd usak_ariza_aco_streamlit
###2) Sanal ortam oluştur ve aktif et
python -m venv .venv
# Windows PowerShell
.\.venv\Scripts\Activate.ps1
###3) Gerekli paketleri yükle
pip install -r requirements.txt


##Uygulamayı Çalıştırma
python -m streamlit run main.py


##Kullanım
Sol menüden ACO parametreleri (karınca sayısı, iterasyon sayısı, alpha, beta, rho) ayarlanır.
“Rotayı Hesapla” butonuna basılır.
Çıktı olarak:
Harita üzerinde en iyi rota
Yakınsama grafiği (iterasyonlara göre en iyi mesafe)
En iyi toplam mesafe (km)
gösterilir.
