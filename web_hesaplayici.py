import streamlit as st
import pandas as pd

# Türkiye formatı için yardımcı fonksiyon
def format_tr(miktar):
    return f"{miktar:,.2f}".replace(",", "X").replace(".", ",").replace("X", ".")

# Sayfa Ayarları
st.set_page_config(page_title="Birtan Hesaplar", page_icon="💳", layout="centered")

st.title("💳 Birtan Hesaplar")
st.markdown("### Kredi Kartı Taksit ve Asgari Ödeme Simülatörü")

# Kullanıcı girdilerini yan yana iki kolon halinde alıyoruz
col1, col2 = st.columns(2)

with col1:
    toplam_borc = st.number_input("Toplam Borç (TL)", value=70000.0, step=1000.0)
    akdi_faiz = st.number_input("Aylık Akdi Faiz (%)", value=4.25, step=0.1) / 100

with col2:
    kapanis_ayi = st.number_input("Kapanış Ayı", value=4, step=1, min_value=1)
    asgari_oran = st.number_input("Asgari Ödeme Oranı (%)", value=40.0, step=5.0) / 100

# Hesapla Butonu
if st.button("Tabloyu Oluştur", type="primary"):
    efektif_faiz = akdi_faiz * 1.30
    kalan_borc = toplam_borc
    
    toplam_odenen_tutar = 0
    toplam_faiz_tutari = 0
    
    # Tablo verilerini tutacağımız liste
    tablo_verileri = []
    
    for ay in range(1, int(kapanis_ayi) + 1):
        faiz = 0 if ay == 1 else kalan_borc * efektif_faiz
        donem_borcu = kalan_borc + faiz
        
        # Sondan bir önceki ay: Eşitleme kontrolü
        if ay == kapanis_ayi - 1:
            standart_asgari = donem_borcu * asgari_oran
            beklenen_kalan = donem_borcu - standart_asgari
            beklenen_son_ay = beklenen_kalan * (1 + efektif_faiz)
            
            if beklenen_son_ay > standart_asgari:
                odeme = donem_borcu * (1 + efektif_faiz) / (2 + efektif_faiz)
            else:
                odeme = standart_asgari
                
        # Son ay: Kalan tüm borcu kapat
        elif ay == kapanis_ayi:
            odeme = donem_borcu 
            
        # Standart aylar
        else:
            odeme = donem_borcu * asgari_oran
            
        kalan_borc = donem_borcu - odeme
        toplam_odenen_tutar += odeme
        toplam_faiz_tutari += faiz
        
        # Her ayın verisini listeye ekle
        tablo_verileri.append({
            "Ay": f"{ay}. Ay",
            "Dönem Borcu": f"{format_tr(donem_borcu)} TL",
            "Faiz/Vergi": f"{format_tr(faiz)} TL",
            "Ödenecek Tutar": f"{format_tr(odeme)} TL",
            "Kalan Borç": f"{format_tr(abs(kalan_borc))} TL"
        })
        
    # Verileri Pandas DataFrame'e çevirip ekrana basıyoruz
    df = pd.DataFrame(tablo_verileri)
    st.table(df)
    
    # Toplamları renkli bilgi kutucuklarında gösteriyoruz
    st.error(f"**Toplam Ödenen Faiz/Vergi:** {format_tr(toplam_faiz_tutari)} TL")
    st.success(f"**Toplam Cebinizden Çıkan Para:** {format_tr(toplam_odenen_tutar)} TL")