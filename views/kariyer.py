import streamlit as st

from core import q, yaz, e, kullanici, sayfa_basligi, alt_bilgi, tarih_tr, simdi

sayfa_basligi("İç İlanlar ve Eğitimler", "Kurum içi açık pozisyonlar, eğitim ve mentorluk programları",
              "İnsan Kaynakları Müdürlüğü")
k = kullanici()

tur = st.segmented_control("Tür", ["Tümü", "İç İlan", "Eğitim", "Mentorluk"], default="Tümü")
sql, p = "SELECT * FROM ilanlar", []
if tur and tur != "Tümü":
    sql += " WHERE tur=?"; p.append(tur)

for il in q(sql + " ORDER BY son_basvuru", p):
    basvurdu = k and q("SELECT 1 FROM basvurular WHERE ilan_id=? AND kullanici=?", (il["id"], k["ad"]), tek=True)
    with st.container(border=True):
        a, b = st.columns([5, 1.3], vertical_alignment="center")
        a.markdown(f"<span class='rozet'>{e(il['tur'])}</span><b>{e(il['baslik'])}</b><br>"
                   f"<span class='kucuk'>{e(il['birim'])} · {e(il['lokasyon'])} · Son başvuru "
                   f"{tarih_tr(il['son_basvuru'], False)}</span><br><span style='font-size:13.5px'>"
                   f"{e(il['aciklama'])}</span>", unsafe_allow_html=True)
        etiket = "Başvur" if il["tur"] == "İç İlan" else "Kayıt ol"
        if basvurdu:
            b.markdown("<span class='rozet yesil'>Başvurunuz alındı</span>", unsafe_allow_html=True)
        elif k:
            with b.popover(etiket, use_container_width=True):
                notu = st.text_area("Kısa not (isteğe bağlı)", key=f"not_{il['id']}")
                if st.button("Gönder", key=f"bsv_{il['id']}", type="primary"):
                    yaz("INSERT OR IGNORE INTO basvurular VALUES (?,?,?,?)", (il["id"], k["ad"], notu, simdi()))
                    st.rerun()
        else:
            b.caption("Başvuru için giriş yapınız")

st.caption("İç ilan başvurularınız yöneticinize bilgi olarak iletilir. Değerlendirme İK tarafından yapılır.")
alt_bilgi("Kariyer")
