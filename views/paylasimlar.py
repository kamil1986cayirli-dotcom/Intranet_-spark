import streamlit as st

from core import q, yaz, e, kullanici, sayfa_basligi, alt_bilgi, simdi

sayfa_basligi("Paylaşımlar ve Teşekkürler", "Çalışma arkadaşlarınıza teşekkür edin, başarıları paylaşın",
              "Kurumsal İletişim Müdürlüğü")
k = kullanici()

if k:
    t1, t2 = st.tabs(["Teşekkür et", "Paylaşım yap"])
    with t1:
        with st.form("tesekkur", clear_on_submit=True):
            kisiler = [p["ad"] for p in q("SELECT ad FROM personel ORDER BY ad") if p["ad"] != k["ad"]]
            hedef = st.selectbox("Kime?", kisiler)
            metin = st.text_area("Neden teşekkür ediyorsunuz?", max_chars=400)
            if st.form_submit_button("Teşekkür gönder", type="primary") and metin.strip():
                yaz("INSERT INTO paylasimlar (tur,yazan,birim,hedef,metin,tarih) VALUES (?,?,?,?,?,?)",
                    ("Teşekkür", k["ad"], k["birim"], hedef, metin.strip(), simdi()))
                st.rerun()
    with t2:
        with st.form("paylasim", clear_on_submit=True):
            metin = st.text_area("Ne paylaşmak istersiniz?", max_chars=600)
            if st.form_submit_button("Paylaş", type="primary") and metin.strip():
                yaz("INSERT INTO paylasimlar (tur,yazan,birim,metin,tarih) VALUES (?,?,?,?,?)",
                    ("Paylaşım", k["ad"], k["birim"], metin.strip(), simdi()))
                st.rerun()
else:
    st.info("Paylaşım yapmak, teşekkür etmek ve yorum yazmak için giriş yapınız.")

filtre = st.segmented_control("Göster", ["Tümü", "Teşekkür", "Paylaşım"], default="Tümü")
sql, p = "SELECT * FROM paylasimlar", []
if filtre and filtre != "Tümü":
    sql += " WHERE tur=?"; p.append(filtre)

for s in q(sql + " ORDER BY id DESC", p):
    with st.container(border=True):
        if s["tur"] == "Teşekkür":
            ust = (f"<span class='rozet yesil'>Teşekkür</span><b>{e(s['yazan'])}</b> → <b>{e(s['hedef'])}</b>")
        else:
            ust = f"<b>{e(s['yazan'])}</b>"
        st.markdown(f"{ust} <span class='kucuk'>· {e(s['birim'])} · {s['tarih']}</span><br>"
                    f"<div style='margin-top:4px;font-size:14px'>{e(s['metin'])}</div>", unsafe_allow_html=True)
        yorumlar = q("SELECT * FROM yorumlar WHERE paylasim_id=? ORDER BY id", (s["id"],))
        a, b = st.columns([1, 7])
        anahtar = f"beg_{s['id']}"
        if a.button(f"👍 {s['begeni']}", key=f"b_{s['id']}", disabled=(not k) or anahtar in st.session_state):
            yaz("UPDATE paylasimlar SET begeni=begeni+1 WHERE id=?", (s["id"],))
            st.session_state[anahtar] = True
            st.rerun()
        b.caption(f"{len(yorumlar)} yorum")
        for y in yorumlar:
            st.markdown(f"<div style='font-size:13.5px;margin-left:10px;border-left:2px solid #DDE2EA;"
                        f"padding-left:8px'><b>{e(y['yazan'])}</b>: {e(y['metin'])}</div>", unsafe_allow_html=True)
        if k:
            with st.form(f"y_{s['id']}", clear_on_submit=True, border=False):
                c1, c2 = st.columns([6, 1])
                ym = c1.text_input("Yorum", label_visibility="collapsed", placeholder="Yorum yazın…")
                if c2.form_submit_button("Gönder") and ym.strip():
                    yaz("INSERT INTO yorumlar (paylasim_id,yazan,metin,tarih) VALUES (?,?,?,?)",
                        (s["id"], k["ad"], ym.strip(), simdi()))
                    st.rerun()

st.caption("Paylaşımlar kurum içi iletişim kurallarına tabidir. Uygunsuz içerik Kurumsal İletişim tarafından kaldırılır.")
alt_bilgi("Paylaşımlar")
