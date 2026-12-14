import streamlit as st

from core import q, yaz, kullanici, sayfa_basligi, alt_bilgi, olc
from uygulamalar import UYGULAMALAR, uygulama_karti

sayfa_basligi("Uygulamalar ve Araçlar",
              "Kurumsal hesabınızla bir kez oturum açtığınızda uygulamalara tekrar şifre girmeden geçersiniz",
              "Bilgi Sistemleri Müdürlüğü")
k = kullanici()
favs = {r["uygulama"] for r in q("SELECT uygulama FROM favoriler WHERE kullanici=?", (k["ad"],))} if k else set()


def fav_degistir(ad):
    if ad in favs:
        yaz("DELETE FROM favoriler WHERE kullanici=? AND uygulama=?", (k["ad"], ad))
    else:
        yaz("INSERT OR IGNORE INTO favoriler VALUES (?,?)", (k["ad"], ad))
    st.rerun()


c1, c2 = st.columns([2, 1])
ara = c1.text_input("Uygulama ara", placeholder="Örn. bordro, rapor, şifre, HGS…")
gruplar = sorted({u[2] for u in UYGULAMALAR})
grup = c2.selectbox("Grup", ["Tümü"] + gruplar)
if not k:
    st.caption("Favori uygulamalarınızı ana sayfada görmek için giriş yapınız.")

if favs and not ara and grup == "Tümü":
    st.markdown("**Favorilerim**")
    cols = st.columns(4)
    for i, u in enumerate([u for u in UYGULAMALAR if u[0] in favs]):
        with cols[i % 4]:
            uygulama_karti(u[0], u[1], True, fav_degistir, key="f")

for g in gruplar:
    if grup != "Tümü" and g != grup:
        continue
    liste = [u for u in UYGULAMALAR if u[2] == g and (not ara or ara.lower() in " ".join(u).lower())]
    if not liste:
        continue
    st.markdown(f"**{g}**")
    cols = st.columns(4)
    for i, u in enumerate(liste):
        with cols[i % 4]:
            uygulama_karti(u[0], u[1], u[0] in favs, fav_degistir if k else None, key=g)

if ara:
    olc("uygulama_arama", ara)
st.caption("Erişiminiz olmayan bir uygulama için: Talepler > Bilgi Sistemleri > Uygulama yetki talebi.")
alt_bilgi("Uygulamalar")
