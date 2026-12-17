# ZeroTry — İçerik Portföyü ve Yayın Karar Destek Sistemi (`zerotry-curation-dss`)

Yayın platformları için kısıtlı bütçe ve katalog kapasitesi altında **en yüksek stratejik değere sahip içerik portföyünü** oluşturmaya yardımcı olan, **AHP (Analitik Hiyerarşi Süreci)** ve **TOPSIS** tabanlı interaktif karar destek sistemi.

---

## 1. Proje Amacı

Bir yayın platformunun içerik satın alma/lisanslama sürecinde tek bir metriğe (ör. sadece IMDb/TMDB puanı) bakarak karar vermek bütçe verimliliğini düşürür. Bu proje, TMDB veri seti (`tmdb_top_10k_movies_2026.csv.csv`) üzerinde veri temizleme ve özellik mühendisliği uygulayarak (`zeroTryKDS.ipynb`), yöneticinin stratejik önceliklerine göre dinamik kararlar üreten bir panel (`stApp.py`) sunar:

- **Çok Kriterli Karar Verme (AHP + TOPSIS):**
  - Kullanıcı yan panelden 6 stratejik kriterin önem ağırlığını (1–5) belirler: **Kalite** (`vote_average`), **Güven** (`vote_count`), **Trend** (`popularity`), **Güncellik** (`release_date`), **CDC** *(Cultural Diversity Coefficient — İngilizce dışı yapımlara verilen stratejik öncelik)* ve **Sinerji** *(tür + dil uyumu)*.
  - Girilen önceliklerden **AHP ikili karşılaştırma matrisi** oluşturulup kriter ağırlıkları hesaplanır.
  - **TOPSIS** yöntemiyle ideal pozitif ve ideal negatif çözümlere olan uzaklıklara göre her içerik için 0–100 arası **Nihai Uygunluk Skoru (`NUS`)** ve birim maliyet başına verimliliği ölçen **Yatırım Getirisi (`ROI = NUS / Maliyet Puanı`)** dinamik olarak güncellenir.
- **Katalog ve Senaryo Yönetimi:** Bütçe ve slot kapasitesi limitleri içinde kataloğa içerik ekleme/çıkarma, KPI göstergeleri (**Prestij Seviyesi**, **ZVE / Katalog Sağlığı**, **Bütçe**, **Doluluk**) ve JSON tabanlı senaryo paketi kaydetme/yükleme desteği sunar.

---

## 2. Kullanılan Teknolojiler

- **Dil & Veri İşleme:** Python 3, Pandas, NumPy
- **Karar Destek Yöntemleri:** AHP (Analytic Hierarchy Process), TOPSIS
- **Arayüz & Görselleştirme:** Streamlit, Plotly (`go.Indicator`)
- **Veri Hazırlama:** Jupyter Notebook (`zeroTryKDS.ipynb`)

---

## 3. Ekran Görüntüleri

### Katalog Yönetim Merkezi (`📋 Katalog`)
![Katalog Yönetim Merkezi](./assets/dashboard_katalog.png)

### Aday İçerik Keşif Paneli (`🔍 Keşif`)
![Aday İçerik Keşif Paneli](./assets/dashboard_kesif.png)

---

## 4. Kurulum ve Çalıştırma

```bash
# 1. Repoyu klonlayın
git clone https://github.com/erdalturk/zerotry-curation-dss.git
cd zerotry-curation-dss

# 2. Sanal ortam oluşturup bağımlılıkları yükleyin
python -m venv .venv
.venv\Scripts\activate      # Windows
# source .venv/bin/activate # macOS / Linux

pip install -r requirements.txt

# 3. Uygulamayı başlatın
streamlit run stApp.py
```

---

### Dosya Yapısı

- `stApp.py` — Streamlit tabanlı interaktif karar destek paneli
- `zeroTryKDS.ipynb` — Veri temizleme, özellik üretimi ve analiz defteri
- `zerotryHazirData.csv` — Panelin kullandığı işlenmiş veri seti
- `tmdb_top_10k_movies_2026.csv.csv` — Ham TMDB film veri seti
- `requirements.txt` — Python bağımlılıkları
