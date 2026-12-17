import plotly.graph_objects as go
import streamlit as st
import pandas as pd
import numpy as np
import json
import os

# --- 1. AYARLAR VE GÖRSEL İYİLEŞTİRME (CSS) ---
st.set_page_config(
    page_title="ZeroTry Elite Panel",
    layout="wide",
    page_icon="ZERO TRY LOGO.png" if os.path.exists("ZERO TRY LOGO.png") else "🛡️",
)

st.markdown("""
    <style>
    :root { --gold: #D4AF37; --dark: #0E1117; }
    
    /* Genel Arka Plan */
    .stApp { background-color: var(--dark); color: #f0f0f0; }

    /* --- TABLO HİZALAMA (VERTICAL ALIGN) --- */
    /* Satır içindeki her bir kolonun dikeyde ortalanması */
    div[data-testid="stHorizontalBlock"] {
        align-items: center !important;
    }

    /* Tablo verilerinin dikeyde butonla aynı hizaya gelmesi için ek ayar */
    div[data-testid="column"] {
        display: flex;
        flex-direction: column;
        justify-content: center;
    }

    /* Sıralama Oku Hizalaması */
    div[data-testid="stHorizontalBlock"] div:last-child button {
        margin-top: 28px !important;
        height: 42px !important;
    }

    /* Buton Tasarımları */
    button[key^="add_"] { background-color: #28a745 !important; color: white !important; border:none; }
    button[key^="rem_"] { background-color: #dc3545 !important; color: white !important; border:none; }
    
    /* Gereksiz marjları daraltma */
    [data-testid="stHorizontalBlock"] { margin-bottom: -8px !important; }
            
    /* --- INFO (TOOLTIP) KUTUCUKLARI KESİN ÇÖZÜM --- */
    /* İkonun Kendisi */
    .info-icon {
        position: absolute;
        top: 10px;
        left: 12px;
        cursor: help;
        color: rgba(255,255,255,0.3);
        font-size: 18px;
        font-family: sans-serif;
        display: inline-flex; /* div yapısını korumak için */
        align-items: center;
        justify-content: center;
        transition: 0.3s;
        z-index: 900;
    }
    
    .info-icon:hover {
        color: var(--gold);
        transform: scale(1.1);
    }

    /* Tooltip'in Gizli Hali (Varsayılan) */
    .info-icon .info-tooltip {
        visibility: hidden !important; /* Kesin gizlilik */
        opacity: 0 !important;         /* Tamamen şeffaf */
        position: absolute;
        top: 25px; /* İkonun biraz altında */
        left: 0;
        width: max-content;
        max-width: 220px;
        background-color: #1a1e24;
        color: #ddd;
        text-align: left;
        border-radius: 6px;
        padding: 10px;
        border: 1px solid rgba(212,175,55,0.5);
        box-shadow: 0px 4px 12px rgba(0,0,0,0.6);
        font-size: 12.5px;
        font-family: sans-serif;
        font-style: normal;
        font-weight: normal;
        line-height: 1.4;
        transition: opacity 0.3s ease, visibility 0.3s ease !important;
        pointer-events: none; /* Fare etkileşimlerini yoksay */
        z-index: 9999 !important; /* Her şeyin üstünde olmalı */
    }

    /* İkona Hover (Üzerine Gelme) Durumu */
    .info-icon:hover .info-tooltip {
        visibility: visible !important; /* Hover'da göster */
        opacity: 1 !important;          /* Hover'da belirginleş */
    }
    </style>
""", unsafe_allow_html=True)

# --- 2. VERİ YÜKLEME ---
@st.cache_data
def load_base_data():
    df = pd.read_csv('zerotryHazirData.csv')
    GENRE_MAP = {28:'Aksiyon',12:'Macera',16:'Animasyon',35:'Komedi',80:'Suç',99:'Belgesel',18:'Dram',10751:'Aile',14:'Fantastik',36:'Tarih',27:'Korku',10402:'Müzik',9648:'Gizem',10749:'Romantik',878:'B.Kurgu',10770:'TV Film',53:'Gerilim',10752:'Savaş',37:'Vahşi Batı'}
    def decode(gs):
        try: ids = eval(gs) if isinstance(gs, str) else gs
        except: return "Belirsiz"
        return ", ".join([GENRE_MAP.get(i, 'Diğer') for i in ids])
    df['türler'] = df['genre_ids'].apply(decode)
    return df

# --- 3. SESSION STATE ---
DEFAULTS = {"butce": 15000.0, "kapasite": 400.0, "cdc_bias": 0.8, "p1": 5, "p2": 3, "p3": 2, "p4": 2, "p5": 4, "p6": 3}

if 'df' not in st.session_state: st.session_state.df = load_base_data()
if 'active_pkg' not in st.session_state: st.session_state.active_pkg = None
if 'sort_asc' not in st.session_state: st.session_state.sort_asc = False
for k, v in DEFAULTS.items():
    if k not in st.session_state: st.session_state[k] = v

# --- 4. PAKET AKSİYONLARI ---
def handle_package(action, p_name=None):
    if action == "reset":
        st.session_state.df = load_base_data()
        for k, v in DEFAULTS.items(): st.session_state[k] = v
        st.session_state.active_pkg = None
    elif action == "load":
        # YENİ EKLENEN KLASÖR YOLU VE JSON OKUMA MANTIĞI
        klasor = "kayitli_paketler"
        file_path = os.path.join(klasor, f"{p_name}.json")
        if os.path.exists(file_path):
            with open(file_path, "r", encoding="utf-8") as f:
                data = json.load(f)
                st.session_state.df['is_in_catalog'] = False
                
                # JSON içindeki "filmler" listesinden sadece id'leri çekiyoruz
                film_id_listesi = [film["id"] for film in data.get('filmler', [])]
                st.session_state.df.loc[film_id_listesi, 'is_in_catalog'] = True
                
                settings = data.get('settings', DEFAULTS)
                for k, v in settings.items(): st.session_state[k] = v
                st.session_state.active_pkg = p_name
    st.rerun()

# --- 5. HESAPLAMA MOTORU ---
def run_engine():
    p = [st.session_state.p1, st.session_state.p2, st.session_state.p3, st.session_state.p4, st.session_state.p5, st.session_state.p6]
    m = np.zeros((6,6))
    for i in range(6):
        for j in range(6): m[i,j] = p[i]/p[j]
    weights = (m / m.sum(axis=0)).mean(axis=1)
    df = st.session_state.df
    df['cdcSkoru'] = df['original_language'].apply(lambda x: 100 if x != 'en' else 100 * st.session_state.cdc_bias)
    cols = ['vote_average', 'vote_count_log', 'popularity_final', 'guncellik', 'cdcSkoru', 'sinerjiSkoru']
    d = df[cols].copy(); n = d / np.sqrt((d**2).sum()); wd = n * weights
    vp, vm = wd.max(), wd.min()
    dp, dm = np.sqrt(((wd-vp)**2).sum(axis=1)), np.sqrt(((wd-vm)**2).sum(axis=1))
    df['NUS'] = (dm / (dp + dm) * 100).round(2)
    df['ROI'] = (df['NUS'] / df['maliyet_puani']).round(4)

# --- 6. SIDEBAR ---
with st.sidebar:
    if os.path.exists("ZERO TRY LOGO.png"):
        st.image("ZERO TRY LOGO.png")
    
    st.markdown("### 📦 Paket Yönetimi")
    pkg_input = st.text_input("Paket İsmi", key="pkg_save_name")
    
    klasor_adi = "kayitli_paketler"
    if not os.path.exists(klasor_adi):
        os.makedirs(klasor_adi)

    if st.button("💾 Mevcut Durumu Kaydet", use_container_width=True):
        if pkg_input:
            k_df_save = st.session_state.df[st.session_state.df['is_in_catalog']]
            kaydedilecek_filmler = []
            for idx, row in k_df_save.iterrows():
                kaydedilecek_filmler.append({"id": idx, "title": row['title']})
            
            p_meta = {
                "paket_adi": pkg_input,
                "film_sayisi": len(k_df_save),
                "settings": {k: st.session_state[k] for k in DEFAULTS.keys()},
                "filmler": kaydedilecek_filmler
            }
            
            dosya_yolu = os.path.join(klasor_adi, f"{pkg_input}.json")
            with open(dosya_yolu, "w", encoding="utf-8") as f: 
                json.dump(p_meta, f, ensure_ascii=False, indent=4)
            st.rerun()

    saved = [f for f in os.listdir(klasor_adi) if f.endswith(".json")]
    for f in saved:
        p_name = f.replace(".json", "")
        is_active = st.session_state.active_pkg == p_name
        with st.container():
            c1, c2 = st.columns([4, 1])
            if c1.button(f"{'⭐ ' if is_active else '📁 '}{p_name}", key=f"p_{p_name}", 
                         use_container_width=True, type="primary" if is_active else "secondary"):
                handle_package("reset" if is_active else "load", p_name)
            if c2.button("🗑️", key=f"d_{p_name}"):
                os.remove(os.path.join(klasor_adi, f))
                st.rerun()
    

    
    st.markdown("---")
    st.markdown("### 🏦 Limitler")
    st.number_input("Bütçe", key="butce", step=500.0)
    st.number_input("Kapasite", key="kapasite", step=10.0)
    
    st.markdown("### 🎯 Strateji")
    
    # Slider başlıkları ve infoları için pratik bir yardımcı fonksiyon
    def slider_label(title, t_title, t_desc):
        st.markdown(f"""
        <div style='display:flex; align-items:center; margin-bottom: 5px; margin-top: 10px;'>
            <div class='info-icon' style='position:relative; top:0; left:0; margin-right:6px; font-size:14px; width:16px; height:16px;'>ⓘ
                <div class='info-tooltip'>
                    <span style="color: #D4AF37; font-weight: bold;">{t_title}</span><br>
                    {t_desc}
                </div>
            </div>
            <span style='color:#f0f0f0; font-size: 14.5px;'>{title}</span>
        </div>
        """, unsafe_allow_html=True)

    slider_label("Kalite", "Kalite (vote_average)", "İzleyicilerin verdiği puanların ortalaması.")
    st.slider("Kalite", 1, 5, key="p1", label_visibility="collapsed")
    
    slider_label("Güven", "Güven (vote_count)", "Kullanılan toplam oy sayısı.")
    st.slider("Güven", 1, 5, key="p2", label_visibility="collapsed")
    
    slider_label("Trend", "Trend (popularity)", "TMDB tarafından filmin ne kadar arandığına bağlı olarak hesaplanan popülarite skoru.")
    st.slider("Trend", 1, 5, key="p3", label_visibility="collapsed")
    
    slider_label("Güncellik", "Güncellik (release_date)", "Filmin vizyona giriş tarihi.")
    st.slider("Güncellik", 1, 5, key="p4", label_visibility="collapsed")
    
    slider_label("CDC", "CDC (Cultural Diversity Coefficient)", "Kültürel Çeşitlilik. İngilizce dışındaki uluslararası yapımlara verilen stratejik önem ve öncelik katsayısı.")
    st.slider("CDC", 1, 5, key="p5", label_visibility="collapsed")
    
    slider_label("Sinerji", "Sinerji Skoru", "Filmin türü ve orijinal dilinin ortak çekim gücü. Örn: Fransız Müzikali, Türk Draması...")
    st.slider("Sinerji", 1, 5, key="p6", label_visibility="collapsed")
    
    slider_label("Global Vizyon (%)", "Global Vizyon", "İngilizce yapımların temel skorlarına uygulanan çarpan. Bu değer düştükçe İngilizce filmlerin puanı baskılanır ve diğer dillerin katalogdaki avantajı artar.")
    st.slider("Global Vizyon (%)", 0.1, 1.0, key="cdc_bias", label_visibility="collapsed")

run_engine()

# --- 7. ANA PANEL ---
st.title("🛡️ ZeroTry Katalog Yönetim Merkezi")
k_df = st.session_state.df[st.session_state.df['is_in_catalog']]
spent = k_df['maliyet_puani'].sum()

#KPI'lar
k1, k2, k3, k4 = st.columns([1.5, 1, 1, 1])

prestij_val = k_df['NUS'].mean() if len(k_df) > 0 else 0
zve_val = k_df['ROI'].mean() if len(k_df) > 0 else 0
kalan_butce = st.session_state.butce - spent
bos_slot = st.session_state.kapasite - len(k_df)

with k1:
    # Prestij grafiğinin sol üstüne info ikonunu serbest şekilde ekliyoruz
    st.markdown('''
    <div style="position: relative; height: 0px; z-index: 999;">
        <div class="info-icon">ⓘ
            <div class="info-tooltip">Nihai Uygunluk Skoru'nun katalog ortalaması</div>
        </div>
    </div>
    ''', unsafe_allow_html=True)
    
    fig = go.Figure(go.Indicator(
        mode="gauge+number",
        value=prestij_val,
        title={'text': "Prestij Seviyesi", 'font': {'size': 15, 'color': '#D4AF37'}},
        number={'suffix': "%", 'font': {'size': 26, 'color': 'white'}},
        gauge={
            'axis': {'range': [0, 100], 'tickwidth': 1, 'tickcolor': "rgba(255,255,255,0.4)"},
            'bar': {'color': "rgba(255,255,255,0)", 'thickness': 0},
            'bgcolor': "rgba(0,0,0,0)",
            'borderwidth': 0,
            'steps': [
                {'range': [0, 40], 'color': "rgba(220, 53, 69, 0.7)"},
                {'range': [40, 50], 'color': "rgba(255, 193, 7, 0.7)"},
                {'range': [50, 100], 'color': "rgba(40, 167, 69, 0.7)"}
            ],
            'threshold': {
                'line': {'color': "black", 'width': 6}, 
                'thickness': 0.8,
                'value': prestij_val
            }
        }
    ))
    
    fig.update_layout(
        height=180, 
        margin=dict(l=40, r=40, t=50, b=10), 
        paper_bgcolor="rgba(0,0,0,0)",
        plot_bgcolor="rgba(0,0,0,0)",
        font={'color': "white"}
    )
    st.plotly_chart(fig, use_container_width=True, config={'displayModeBar': False})

with k2:
    st.markdown(f"""
    <div style="position: relative; background: rgba(255,255,255,0.03); border: 1px solid rgba(212,175,55,0.2); padding: 15px 10px; border-radius: 10px; text-align: center; height: 130px; display:flex; flex-direction:column; justify-content:center;">
        <div class="info-icon">ⓘ
            <div class="info-tooltip">
                <span style="color: #D4AF37; font-weight: bold; font-size: 13.5px;">ZeroTry Verimlilik Endeksi</span><br>
                <span style="color: #bbb; font-size: 11.5px;">Prestij seviyesinin maliyeti karşılama durumu. ROI Ortalaması.</span>
            </div>
        </div>
        <div style="color: #D4AF37; font-size: 14px; font-weight: bold; margin-bottom: 5px;">ZVE (Katalog Sağlığı)</div>
        <div style="color: white; font-size: 30px; font-weight: bold;">{zve_val:.2f}</div>
    </div>
    """, unsafe_allow_html=True)

with k3:
    # Title sadece "Bütçe" yapıldı, info ikonu eklenmedi
    st.markdown(f"""
    <div style="position: relative; background: rgba(255,255,255,0.03); border: 1px solid rgba(212,175,55,0.2); padding: 15px 10px; border-radius: 10px; text-align: center; height: 130px; display:flex; flex-direction:column; justify-content:center;">
        <div style="color: #D4AF37; font-size: 14px; font-weight: bold; margin-bottom: 5px;">Bütçe</div>
        <div style="color: white; font-size: 22px; font-weight: bold;">{spent:.0f} / {st.session_state.butce:.0f}</div>
        <div style="color: #888; font-size: 12px; margin-top: 5px;">Kalan Bütçe: {kalan_butce:.0f}</div>
    </div>
    """, unsafe_allow_html=True)

with k4:
    # Info ikonu eklenmedi
    st.markdown(f"""
    <div style="position: relative; background: rgba(255,255,255,0.03); border: 1px solid rgba(212,175,55,0.2); padding: 15px 10px; border-radius: 10px; text-align: center; height: 130px; display:flex; flex-direction:column; justify-content:center;">
        <div style="color: #D4AF37; font-size: 14px; font-weight: bold; margin-bottom: 5px;">Doluluk</div>
        <div style="color: white; font-size: 26px; font-weight: bold;">{len(k_df)} / {st.session_state.kapasite:.0f}</div>
        <div style="color: #888; font-size: 12px; margin-top: 5px;">Boş Slot: {bos_slot:.0f}</div>
    </div>
    """, unsafe_allow_html=True)
# YENİ KPI KARTLARI BİTİŞİ

t1, t2 = st.tabs(["📋 Katalog", "🔍 Keşif"])

def render_list(curr_df, prefix):
    c_search, c_sort, c_dir = st.columns([3, 1, 0.5])
    search = c_search.text_input("Ara...", key=f"s_{prefix}")
    sort_mapping = {"Nihai Uygunluk Skoru": "NUS", "Yatırım Getirisi (ROI)": "ROI", "Maliyet Puanı": "maliyet_puani"}
    selected_display = c_sort.selectbox("Sırala", list(sort_mapping.keys()), key=f"sb_{prefix}")
    sort_col = sort_mapping[selected_display]
    if c_dir.button("↓" if not st.session_state.sort_asc else "↑", key=f"dir_{prefix}"):
        st.session_state.sort_asc = not st.session_state.sort_asc
        st.rerun()

    f_df = curr_df[curr_df['title'].str.contains(search, case=False) | curr_df['türler'].str.contains(search, case=False)]
    f_df = f_df.sort_values(sort_col, ascending=st.session_state.sort_asc)
    
    total_p = max(1, len(f_df)//10 + (1 if len(f_df)%10>0 else 0))
    page = st.number_input(f"Sayfa ({total_p})", 1, total_p, key=f"pg_{prefix}")
    
    st.markdown("<br>", unsafe_allow_html=True)
    h_ca, h_cb, h_cc, h_cd, h_ce = st.columns([3, 1, 1, 1, 1])
    h_ca.markdown("<span style='color:var(--gold); font-weight:bold;'>Film & Tür</span>", unsafe_allow_html=True)
    h_cb.markdown("""
    <div style='display:flex; align-items:center;'>
        <div class='info-icon' style='position:relative; top:0; left:0; margin-right:6px; font-size:14px; width:16px; height:16px;'>ⓘ
            <div class='info-tooltip'>
                <span style="color: #D4AF37; font-weight: bold;">Nihai Uygunluk Skoru</span><br>
                Belirlediğin stratejik kriterlere (Kalite, Trend vb.) göre filmin 0-100 arası prestij gücü.
            </div>
        </div>
        <span style='color:var(--gold); font-weight:bold;'>NUS</span>
    </div>
    """, unsafe_allow_html=True)
    h_cc.markdown("""
    <div style='display:flex; align-items:center;'>
        <div class='info-icon' style='position:relative; top:0; left:0; margin-right:6px; font-size:14px; width:16px; height:16px;'>ⓘ
            <div class='info-tooltip'>
                <span style="color: #D4AF37; font-weight: bold;">Maliyet Puanı</span><br>
                Filmin popülaritesi ve bilinirliğine göre hesaplanan göreceli lisanslama/yatırım bedeli.
            </div>
        </div>
        <span style='color:var(--gold); font-weight:bold;'>Maliyet</span>
    </div>
    """, unsafe_allow_html=True)
    h_cd.markdown("""
    <div style='display:flex; align-items:center;'>
        <div class='info-icon' style='position:relative; top:0; left:0; margin-right:6px; font-size:14px; width:16px; height:16px;'>ⓘ
            <div class='info-tooltip'>
                <span style="color: #D4AF37; font-weight: bold;">Yatırım Getirisi</span><br>
                Birim maliyet başına üretilen prestij (NUS / Maliyet). 1'in üzeri verimli kabul edilir.
            </div>
        </div>
        <span style='color:var(--gold); font-weight:bold;'>ROI</span>
    </div>
    """, unsafe_allow_html=True)
    h_ce.markdown("<span style='color:var(--gold); font-weight:bold;'>İşlem</span>", unsafe_allow_html=True)
    st.markdown("<div style='border-bottom: 2px solid #333; margin-top: -10px; margin-bottom: 15px;'></div>", unsafe_allow_html=True)
    
    start = (page-1)*10
    for idx, r in f_df.iloc[start:start+10].iterrows():
        ca, cb, cc, cd, ce = st.columns([3, 1, 1, 1, 1])
        ca.markdown(f"**{r['title']}**<br><small style='color:#888'>{r['türler']}</small>", unsafe_allow_html=True)
        cb.write(f"{r['NUS']}")
        cc.write(f"{r['maliyet_puani']}")
        cd.write(f"{r['ROI']}")
        if prefix == "kat":
            if ce.button("Çıkar", key=f"rem_{idx}"):
                st.session_state.df.at[idx, 'is_in_catalog'] = False
                st.rerun()
        else:
            if ce.button("Ekle", key=f"add_{idx}"):
                if spent + r['maliyet_puani'] <= st.session_state.butce and len(k_df) < st.session_state.kapasite:
                    st.session_state.df.at[idx, 'is_in_catalog'] = True
                    st.rerun()
                else: st.error("Limit!")

with t1: render_list(k_df, "kat")
with t2: render_list(st.session_state.df[~st.session_state.df['is_in_catalog']], "aday")