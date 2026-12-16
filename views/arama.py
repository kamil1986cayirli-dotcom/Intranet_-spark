import streamlit as st

from core import q, e, bolum, olc, sayfa_basligi, alt_bilgi, tarih_tr
from uygulamalar import UYGULAMALAR, url


def tr_kucuk(s: str) -> str:
    return (s or "").replace("I", "ı").replace("İ", "i").lower()


terim = st.session_state.get("arama_terimi", "")
sayfa_basligi("Arama sonuçları")
yeni = st.text_input("Aranacak ifade", value=terim, placeholder="Kişi, belge, uygulama, duyuru…")
if yeni != terim:
    st.session_state["arama_terimi"] = terim = yeni.strip()

if not terim:
    st.info("Sağ üstteki arama kutusuna bir ifade yazın.")
    st.stop()

t = tr_kucuk(terim)
kelimeler = [w for w in t.split() if w]


def eslesir(*alanlar):
    metin = tr_kucuk(" ".join(str(a or "") for a in alanlar))
    return all(w in metin for w in kelimeler)


kisiler = [p for p in q("SELECT * FROM personel") if eslesir(p["ad"], p["unvan"], p["birim"], p["uzmanlik"], p["lokasyon"])]
uyg = [u for u in UYGULAMALAR if eslesir(*u)]
belge = [b for b in q("SELECT * FROM belgeler") if eslesir(b["kod"], b["ad"], b["kategori"], b["ozet"], b["tur"])]
icerik = [c for c in q("SELECT * FROM icerik ORDER BY yayin DESC") if eslesir(c["baslik"], c["ozet"], c["metin"], c["kategori"])]
sss = [s for s in q("SELECT * FROM sss") if eslesir(s["konu"], s["soru"], s["cevap"])]
etk = [x for x in q("SELECT * FROM etkinlikler") if eslesir(x["ad"], x["aciklama"], x["tur"])]
ilan = [x for x in q("SELECT * FROM ilanlar") if eslesir(x["baslik"], x["aciklama"], x["birim"], x["tur"])]

fikir = [o for o in q("SELECT * FROM oneriler WHERE panoda=1") if eslesir(o["baslik"], o["metin"], o["alan"], o["tur"])]
toplam = sum(map(len, [kisiler, uyg, belge, icerik, sss, etk, ilan, fikir]))
if st.session_state.get("_son_olculen") != terim:
    olc("arama", terim, toplam)
    st.session_state["_son_olculen"] = terim

st.markdown(f"<div class='kucuk'>“{e(terim)}” için {toplam} sonuç</div>", unsafe_allow_html=True)

if toplam == 0:
    st.warning("Sonuç bulunamadı. Farklı bir kelime deneyin ya da Sık Sorulan Sorular sayfasına bakın. "
               "Bu arama, içerik ekibinin eksikleri görebilmesi için kaydedildi.")

if sss:
    bolum(f"Sık sorulan sorular ({len(sss)})")
    for s in sss:
        with st.expander(s["soru"]):
            st.write(s["cevap"])
            st.caption(f"Sorumlu birim: {s['sorumlu']}")

if kisiler:
    bolum(f"Kişiler ({len(kisiler)})")
    cols = st.columns(3)
    for i, p in enumerate(kisiler[:9]):
        cols[i % 3].markdown(f"<div class='kart'><h4>{e(p['ad'])}</h4><div class='kucuk'>{e(p['unvan'])}<br>"
                             f"{e(p['birim'])} · Dahili {e(p['dahili'])}<br>{e(p['eposta'])}</div></div>",
                             unsafe_allow_html=True)

if uyg:
    bolum(f"Uygulamalar ({len(uyg)})")
    cols = st.columns(4)
    for i, u in enumerate(uyg):
        cols[i % 4].link_button(u[0], url(u[0]), use_container_width=True, help=u[1])

if belge:
    bolum(f"Politika, prosedür ve formlar ({len(belge)})")
    for b in belge:
        st.markdown(f"<div class='liste-satir'><b>{e(b['kod'])}</b> · {e(b['ad'])} "
                    f"<span class='rozet'>{e(b['tur'])}</span> <span class='kucuk'>v{e(b['versiyon'])} · "
                    f"Sahibi: {e(b['sahibi'])}</span><br><span class='kucuk'>{e(b['ozet'])}</span></div>",
                    unsafe_allow_html=True)
    st.page_link("views/belgeler.py", label="Belge kütüphanesine git →")

if icerik:
    bolum(f"Haber ve duyurular ({len(icerik)})")
    for c in icerik:
        c1, c2 = st.columns([6, 1])
        c1.markdown(f"<div class='liste-satir'><b>{e(c['baslik'])}</b> <span class='rozet'>{e(c['tur'])}</span>"
                    f"<br><span class='kucuk'>{e(c['ozet'])} · {tarih_tr(c['yayin'], False)}</span></div>",
                    unsafe_allow_html=True)
        if c2.button("Aç", key=f"ara_ic_{c['id']}"):
            st.session_state["icerik_id"] = c["id"]
            st.switch_page("views/haberler.py")

if fikir:
    bolum(f"Fikir panosu ({len(fikir)})")
    for o in fikir:
        st.markdown(f"<div class='liste-satir'><b>{e(o['baslik'])}</b> <span class='rozet'>{e(o['tur'])}</span>"
                    f"<span class='rozet'>{e(o['durum'])}</span><br><span class='kucuk'>{e(o['metin'][:140])}</span></div>",
                    unsafe_allow_html=True)
    st.page_link("views/oneri.py", label="Fikir panosuna git →")

if etk or ilan:
    bolum("Etkinlik, ilan ve eğitimler")
    for x in etk:
        st.markdown(f"<div class='liste-satir'>{e(x['ad'])} <span class='rozet'>Etkinlik</span>"
                    f"<span class='kucuk'> {tarih_tr(x['tarih'], False)} · {e(x['yer'])}</span></div>",
                    unsafe_allow_html=True)
    for x in ilan:
        st.markdown(f"<div class='liste-satir'>{e(x['baslik'])} <span class='rozet'>{e(x['tur'])}</span>"
                    f"<span class='kucuk'> Son başvuru {tarih_tr(x['son_basvuru'], False)}</span></div>",
                    unsafe_allow_html=True)

alt_bilgi("Arama")
