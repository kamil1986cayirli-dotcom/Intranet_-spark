import streamlit as st

from core import q, sayfa_basligi, alt_bilgi

sayfa_basligi("Sık Sorulan Sorular", "Çalışanların en çok sorduğu konular ve yanıtları", "İlgili birimler")

kayitlar = q("SELECT * FROM sss ORDER BY konu, id")
c1, c2 = st.columns([2, 1])
ara = c1.text_input("Soru ara", placeholder="Örn. şifre, izin, masraf")
konu = c2.selectbox("Konu", ["Tümü"] + sorted({s["konu"] for s in kayitlar}))
for s in kayitlar:
    if (konu == "Tümü" or s["konu"] == konu) and (not ara or ara.lower() in (s["soru"] + s["cevap"]).lower()):
        with st.expander(f"{s['soru']}"):
            st.write(s["cevap"])
            st.caption(f"Konu: {s['konu']} · Sorumlu birim: {s['sorumlu']}")
st.caption("Aradığınızı bulamadınız mı? Öneri, Fikir ve Şikâyet sayfasından iletebilir ya da BT Destek 1500'ü arayabilirsiniz.")
alt_bilgi("SSS")
