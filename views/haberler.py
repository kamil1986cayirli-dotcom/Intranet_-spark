import streamlit as st

from core import q, yaz, e, kullanici, sayfa_basligi, alt_bilgi, tarih_tr, simdi
from datetime import date

k = kullanici()
secili = st.session_state.get("icerik_id")

if secili:
    c = q("SELECT * FROM icerik WHERE id=?", (secili,), tek=True)
    if c:
        if st.button("← Tüm haber ve duyurular"):
            st.session_state.pop("icerik_id", None)
            st.rerun()
        st.markdown(f"<span class='rozet'>{e(c['tur'])}</span><span class='rozet'>{e(c['kategori'])}</span>"
                    + ("<span class='rozet kirmizi'>Önemli</span>" if c["onemli"] else ""), unsafe_allow_html=True)
        st.markdown(f"## {c['baslik']}")
        st.markdown(f"<div class='kucuk'>{e(c['birim'])} · Yayın: {tarih_tr(c['yayin'], False)} {c['yayin'][11:]} · "
                    f"İçerik sorumlusu: {e(c['sorumlu'])}</div>", unsafe_allow_html=True)
        st.markdown(f"**{c['ozet']}**")
        st.markdown(c["metin"])
        if c["okuma_onayi"]:
            st.divider()
            if k:
                ok = q("SELECT tarih FROM okundu WHERE icerik_id=? AND kullanici=?", (c["id"], k["ad"]), tek=True)
                if ok:
                    st.success(f"Okuduğunuzu {ok['tarih']} tarihinde onayladınız.")
                elif st.button("Okudum, anladım", type="primary"):
                    yaz("INSERT OR IGNORE INTO okundu VALUES (?,?,?)", (c["id"], k["ad"], simdi()))
                    st.rerun()
            else:
                st.info("Bu duyuru okuma onayı gerektirir. Onay için giriş yapınız.")
        okuyan = q("SELECT COUNT(*) n FROM okundu WHERE icerik_id=?", (c["id"],), tek=True)["n"]
        if c["okuma_onayi"]:
            st.caption(f"{okuyan} kişi okuduğunu onayladı.")
        alt_bilgi(f"İçerik {c['id']}")
        st.stop()

sayfa_basligi("Haberler ve Duyurular", "Kurum içi duyurular, yönetim mesajları ve kurumdan haberler",
              "Kurumsal İletişim Müdürlüğü")

c1, c2, c3 = st.columns([1.2, 2, 1.4])
tur = c1.segmented_control("Tür", ["Tümü", "Duyuru", "Haber"], default="Tümü")
kategoriler = [r["kategori"] for r in q("SELECT DISTINCT kategori FROM icerik ORDER BY kategori")]
kat = c2.multiselect("Kategori", kategoriler, placeholder="Tüm kategoriler")
ara = c3.text_input("Bu sayfada ara")

sql, p = "SELECT * FROM icerik WHERE 1=1", []
if tur and tur != "Tümü":
    sql += " AND tur=?"; p.append(tur)
if kat:
    sql += f" AND kategori IN ({','.join('?' * len(kat))})"; p += kat
sql += " ORDER BY yayin DESC"
liste = [c for c in q(sql, p) if not ara or ara.lower() in (c["baslik"] + c["ozet"] + c["metin"]).lower()]

okunan = {r["icerik_id"] for r in q("SELECT icerik_id FROM okundu WHERE kullanici=?", (k["ad"],))} if k else set()
for c in liste:
    with st.container(border=True):
        a, b = st.columns([6, 1], vertical_alignment="center")
        rozet = (f"<span class='rozet'>{e(c['tur'])}</span><span class='rozet'>{e(c['kategori'])}</span>"
                 + ("<span class='rozet kirmizi'>Önemli</span>" if c["onemli"] else "")
                 + ("<span class='rozet yesil'>Okundu</span>" if c["id"] in okunan else
                    ("<span class='rozet turuncu'>Okuma onayı gerekli</span>" if c["okuma_onayi"] else "")))
        a.markdown(f"{rozet}<br><b style='font-size:15.5px'>{e(c['baslik'])}</b><br>"
                   f"<span style='font-size:14px'>{e(c['ozet'])}</span><br>"
                   f"<span class='kucuk'>{e(c['birim'])} · {tarih_tr(c['yayin'], False)}</span>", unsafe_allow_html=True)
        if b.button("Oku", key=f"oku_{c['id']}", use_container_width=True):
            st.session_state["icerik_id"] = c["id"]
            st.rerun()
if not liste:
    st.caption("Kriterlere uygun içerik bulunamadı.")

alt_bilgi("Haberler")
