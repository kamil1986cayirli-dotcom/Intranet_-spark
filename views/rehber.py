import pandas as pd
import streamlit as st

from core import q, e, sayfa_basligi, alt_bilgi, tarih_tr

sayfa_basligi("Personel Rehberi", "Ad, unvan, birim, lokasyon veya uzmanlık alanına göre arayın",
              "İnsan Kaynakları Müdürlüğü")

kisiler = q("SELECT p.*, y.ad AS yonetici FROM personel p LEFT JOIN personel y ON p.yonetici_id=y.id ORDER BY p.ad")
c1, c2, c3, c4 = st.columns([2.2, 1.4, 1.4, 1])
ara = c1.text_input("Ara", placeholder="Örn. bordro, Kadıköy, .NET, Selin…")
birim = c2.selectbox("Birim", ["Tümü"] + sorted({p["birim"] for p in kisiler}))
lok = c3.selectbox("Lokasyon", ["Tümü"] + sorted({p["lokasyon"] for p in kisiler}))
gorunum = c4.segmented_control("Görünüm", ["Kart", "Liste"], default="Kart")


def uygun(p):
    if birim != "Tümü" and p["birim"] != birim:
        return False
    if lok != "Tümü" and p["lokasyon"] != lok:
        return False
    if ara:
        m = " ".join(str(p[x] or "") for x in ("ad", "unvan", "birim", "lokasyon", "uzmanlik", "dahili")).lower()
        return all(w in m for w in ara.lower().split())
    return True


liste = [p for p in kisiler if uygun(p)]
st.caption(f"{len(liste)} kişi")

if gorunum == "Liste":
    df = pd.DataFrame([{"Ad Soyad": p["ad"], "Unvan": p["unvan"], "Birim": p["birim"], "Lokasyon": p["lokasyon"],
                        "Dahili": p["dahili"], "E-posta": p["eposta"], "Yöneticisi": p["yonetici"]} for p in liste])
    st.dataframe(df, hide_index=True, use_container_width=True)
else:
    cols = st.columns(3)
    for i, p in enumerate(liste):
        bas = "".join(w[0] for w in p["ad"].split()[:2])
        with cols[i % 3]:
            with st.container(border=True):
                a, b = st.columns([1, 3.4], vertical_alignment="top")
                a.markdown(f"<div style='width:46px;height:46px;border-radius:50%;background:#E6ECF4;color:#0B3C74;"
                           f"display:flex;align-items:center;justify-content:center;font-weight:700'>{e(bas)}</div>",
                           unsafe_allow_html=True)
                b.markdown(f"<b>{e(p['ad'])}</b><br><span class='kucuk'>{e(p['unvan'])}<br>{e(p['birim'])} · "
                           f"{e(p['lokasyon'])}</span>", unsafe_allow_html=True)
                with st.expander("İletişim ve uzmanlık"):
                    st.markdown(f"**Dahili:** {p['dahili']}  \n**E-posta:** {p['eposta']}  \n"
                                f"**Yöneticisi:** {p['yonetici'] or '—'}  \n**Uzmanlık:** {p['uzmanlik']}  \n"
                                f"**İşe giriş:** {tarih_tr(p['ise_giris'], False)}")

st.caption("Test sürümündeki kişi kayıtları örnektir. Canlı ortamda İK sisteminden günlük olarak güncellenir.")
alt_bilgi("Rehber")
