import pandas as pd
import streamlit as st

from core import q, yaz, kullanici, kad, sayfa_basligi, alt_bilgi, simdi

sayfa_basligi("Öneri ve Şikâyet", "İletiniz ilgili birime yönlendirilir; isterseniz adınızı paylaşmadan gönderebilirsiniz",
              "İnsan Kaynakları Müdürlüğü")
k = kullanici()

with st.form("oneri", clear_on_submit=True):
    c1, c2 = st.columns(2)
    tur = c1.radio("Tür", ["Öneri", "Şikâyet", "Teşekkür"], horizontal=True)
    birim = c2.selectbox("İlgili konu", ["Genel", "Çalışma koşulları", "Saha operasyonu", "Bilgi sistemleri",
                                         "Yemekhane", "Servis / ulaşım", "İş sağlığı ve güvenliği", "Diğer"])
    konu = st.text_input("Konu")
    metin = st.text_area("Açıklama", height=130)
    anonim = st.checkbox("Adım görünmesin (anonim)", value=not k)
    if st.form_submit_button("Gönder", type="primary"):
        if not konu.strip() or not metin.strip():
            st.error("Konu ve açıklama zorunludur.")
        else:
            no = yaz("INSERT INTO talepler (kanal,tur,konu,metin,birim,oncelik,gonderen,anonim,tarih,guncelleme) "
                     "VALUES (?,?,?,?,?,?,?,?,?,?)",
                     ("Öneri/Şikâyet", tur, konu.strip(), metin.strip(), birim, "Normal", kad(), int(anonim),
                      simdi(), simdi()))
            st.success(f"İletiniz alındı. Takip numarası: **ÖŞ-{no:05d}**")

if k:
    rows = q("SELECT * FROM talepler WHERE kanal='Öneri/Şikâyet' AND gonderen=? ORDER BY id DESC", (k["ad"],))
    if rows:
        st.markdown("**Gönderdiklerim**")
        st.dataframe(pd.DataFrame([{"No": f"ÖŞ-{r['id']:05d}", "Tür": r["tur"], "Konu": r["konu"],
                                    "Durum": r["durum"], "Yanıt": r["cevap"] or "", "Tarih": r["tarih"]} for r in rows]),
                     hide_index=True, use_container_width=True)
alt_bilgi("Öneri")
