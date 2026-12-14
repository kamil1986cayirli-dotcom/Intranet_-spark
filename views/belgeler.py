from datetime import date

import streamlit as st

from core import q, e, sayfa_basligi, alt_bilgi, tarih_tr

sayfa_basligi("Politika, Prosedür ve Formlar",
              "Yürürlükteki kurumsal belgeler; her belgenin sahibi, versiyonu ve gözden geçirme tarihi bellidir",
              "Belge sahibi birimler")

belgeler = q("SELECT * FROM belgeler ORDER BY kategori, kod")
c1, c2, c3 = st.columns([2, 1.3, 1.3])
ara = c1.text_input("Belge ara", placeholder="Kod, ad veya konu")
kat = c2.selectbox("Birim", ["Tümü"] + sorted({b["kategori"] for b in belgeler}))
tur = c3.selectbox("Belge türü", ["Tümü"] + sorted({b["tur"] for b in belgeler}))

bugun = date.today().isoformat()
liste = [b for b in belgeler
         if (kat == "Tümü" or b["kategori"] == kat) and (tur == "Tümü" or b["tur"] == tur)
         and (not ara or ara.lower() in (b["kod"] + b["ad"] + b["ozet"]).lower())]
st.caption(f"{len(liste)} belge")

for b in liste:
    gecikmis = b["gozden_gecirme"] < bugun
    with st.container(border=True):
        a, c = st.columns([5, 1.2], vertical_alignment="center")
        durum = ("<span class='rozet turuncu'>Gözden geçirme tarihi geçti</span>" if gecikmis
                 else "<span class='rozet yesil'>Güncel</span>")
        a.markdown(f"<b>{e(b['kod'])}</b> · <b>{e(b['ad'])}</b> <span class='rozet'>{e(b['tur'])}</span>{durum}<br>"
                   f"<span style='font-size:13.5px'>{e(b['ozet'])}</span><br>"
                   f"<span class='kucuk'>Sahibi: {e(b['sahibi'])} ({e(b['kategori'])}) · v{e(b['versiyon'])} · "
                   f"Yürürlük {tarih_tr(b['yururluk'], False)} · Gözden geçirme {tarih_tr(b['gozden_gecirme'], False)}"
                   f"</span>", unsafe_allow_html=True)
        c.download_button("İndir", data=(f"{b['kod']} {b['ad']} v{b['versiyon']}\n\n{b['ozet']}\n\n"
                                         "(Test sürümü: belge içeriği EBYS'den bağlanacaktır.)").encode("utf-8"),
                          file_name=f"{b['kod']}.txt", key=f"ind_{b['id']}", use_container_width=True)

st.caption("Belgelerin güncel sürümü EBYS'dedir; intranet belgeleri oradan okur. Eski sürümler arşivde tutulur.")
alt_bilgi("Belgeler")
