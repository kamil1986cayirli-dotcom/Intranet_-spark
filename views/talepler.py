import pandas as pd
import streamlit as st

from core import q, yaz, kullanici, giris_gerekli, sayfa_basligi, alt_bilgi, simdi

sayfa_basligi("Talepler", "Bilgi Sistemleri, İdari İşler ve İSG talepleriniz tek yerden",
              "Bilgi Sistemleri Müdürlüğü")

KANALLAR = {
    "Bilgi Sistemleri": ["Arıza (bilgisayar, yazıcı, ağ)", "Şifre sıfırlama", "Uygulama yetki talebi",
                         "Yeni donanım / yazılım", "Saha cihazı (el terminali, kamera, bariyer yazılımı)"],
    "İdari İşler": ["Bina / ofis arızası", "Kırtasiye ve sarf malzemesi", "Araç talebi", "Toplantı salonu",
                    "Kartvizit"],
    "İş Sağlığı ve Güvenliği": ["Ramak kala bildirimi", "Tehlikeli durum bildirimi", "KKD (kişisel koruyucu) talebi"],
}

if giris_gerekli():
    k = kullanici()
    t1, t2 = st.tabs(["Yeni talep", "Taleplerim"])
    with t1:
        c1, c2 = st.columns(2)
        kanal = c1.selectbox("Talep birimi", list(KANALLAR))
        tur = c2.selectbox("Talep türü", KANALLAR[kanal])
        with st.form("talep", clear_on_submit=True):
            konu = st.text_input("Kısa başlık")
            metin = st.text_area("Açıklama", placeholder="Ne oldu, nerede, ne zamandan beri?")
            c3, c4 = st.columns(2)
            lokasyon = c3.text_input("Lokasyon / otopark", placeholder="Örn. Yenikapı, GM 3. kat")
            oncelik = c4.select_slider("Öncelik", ["Düşük", "Normal", "Yüksek", "Acil"], value="Normal")
            if st.form_submit_button("Talebi gönder", type="primary"):
                if not konu.strip():
                    st.error("Kısa başlık zorunludur.")
                else:
                    no = yaz("INSERT INTO talepler (kanal,tur,konu,metin,birim,oncelik,gonderen,tarih,guncelleme) "
                             "VALUES (?,?,?,?,?,?,?,?,?)",
                             (kanal, tur, konu.strip(), f"{metin}\nLokasyon: {lokasyon}", kanal, oncelik, k["ad"],
                              simdi(), simdi()))
                    st.success(f"Talebiniz alındı. Takip numarası **TL-{no:05d}**. Durum değişikliklerini "
                               f"'Taleplerim' sekmesinden izleyebilirsiniz.")
        if kanal == "İş Sağlığı ve Güvenliği":
            st.warning("Acil bir durumda önce sahayı güvene alın ve 112'yi arayın; ardından bölge şefinize haber verin.")
    with t2:
        rows = q("SELECT * FROM talepler WHERE gonderen=? AND kanal!='Öneri/Şikâyet' ORDER BY id DESC", (k["ad"],))
        if not rows:
            st.caption("Henüz talebiniz yok.")
        else:
            st.dataframe(pd.DataFrame([{"No": f"TL-{r['id']:05d}", "Birim": r["kanal"], "Tür": r["tur"],
                                        "Başlık": r["konu"], "Öncelik": r["oncelik"], "Durum": r["durum"],
                                        "Yanıt": r["cevap"] or "", "Son güncelleme": r["guncelleme"]} for r in rows]),
                         hide_index=True, use_container_width=True)

alt_bilgi("Talepler")
