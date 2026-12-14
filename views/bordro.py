from datetime import date

import pandas as pd
import streamlit as st

from core import q, yaz, kullanici, giris_gerekli, sayfa_basligi, alt_bilgi, simdi, AYLAR
from uygulamalar import url

sayfa_basligi("Bordro ve Belge Talepleri", "Bordro görüntüleme ve İK'dan resmi belge talebi",
              "İnsan Kaynakları Müdürlüğü")

if giris_gerekli():
    k = kullanici()
    t1, t2 = st.tabs(["Bordrolarım", "Belge talebi"])
    with t1:
        bugun = date.today()
        aylar = []
        for i in range(1, 7):
            y, a = bugun.year, bugun.month - i
            while a <= 0:
                a += 12; y -= 1
            aylar.append(f"{AYLAR[a - 1]} {y}")
        st.dataframe(pd.DataFrame({"Dönem": aylar, "Ödeme tarihi": ["Ayın 15'i"] * 6,
                                   "Durum": ["Yayınlandı"] * 6}), hide_index=True, use_container_width=True)
        st.link_button("Bordromu İK Portalı'nda aç", url("İK Portalı"))
        st.caption("Bordro içerikleri kişisel veri olduğu için yalnızca İK Portalı'nda, kimlik doğrulamasıyla gösterilir.")
    with t2:
        with st.form("belge", clear_on_submit=True):
            tur = st.selectbox("Belge", ["Çalışma belgesi", "Maaş yazısı (banka/kredi)", "SGK hizmet dökümü",
                                         "Vize için çalışma yazısı", "Diğer"])
            amac = st.text_input("Nereye verilecek / açıklama")
            dil = st.radio("Dil", ["Türkçe", "İngilizce"], horizontal=True)
            if st.form_submit_button("Talep oluştur", type="primary"):
                no = yaz("INSERT INTO talepler (kanal,tur,konu,metin,birim,oncelik,gonderen,tarih,guncelleme) "
                         "VALUES (?,?,?,?,?,?,?,?,?)",
                         ("İK Belge", tur, tur, f"{amac} ({dil})", "İnsan Kaynakları", "Normal", k["ad"], simdi(), simdi()))
                st.success(f"Talebiniz alındı (No: TL-{no:05d}). Belge 2 iş günü içinde e-postanıza gönderilir.")
        onceki = q("SELECT id, tur, durum, tarih FROM talepler WHERE kanal='İK Belge' AND gonderen=? ORDER BY id DESC",
                   (k["ad"],))
        if onceki:
            st.markdown("**Önceki belge taleplerim**")
            st.dataframe(pd.DataFrame([{"No": f"TL-{r['id']:05d}", "Belge": r["tur"], "Durum": r["durum"],
                                        "Tarih": r["tarih"]} for r in onceki]), hide_index=True, use_container_width=True)

alt_bilgi("Bordro")
