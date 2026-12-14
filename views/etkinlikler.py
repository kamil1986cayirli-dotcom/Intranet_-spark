from datetime import date

import streamlit as st

from core import q, yaz, e, kullanici, sayfa_basligi, alt_bilgi, tarih_tr, AYLAR

sayfa_basligi("Etkinlik Takvimi", "Kurum içi etkinlikler, eğitim oturumları, tatbikatlar ve toplantılar",
              "Kurumsal İletişim Müdürlüğü")
k = kullanici()

tur = st.segmented_control("Tür", ["Tümü", "Sosyal", "Eğitim", "İSG", "Toplantı"], default="Tümü")
sql, p = "SELECT * FROM etkinlikler WHERE tarih>=?", [date.today().isoformat()]
if tur and tur != "Tümü":
    sql += " AND tur=?"; p.append(tur)
etk = q(sql + " ORDER BY tarih", p)

for ev in etk:
    katilan = q("SELECT COUNT(*) n FROM katilim WHERE etkinlik_id=?", (ev["id"],), tek=True)["n"]
    ben = k and q("SELECT 1 FROM katilim WHERE etkinlik_id=? AND kullanici=?", (ev["id"], k["ad"]), tek=True)
    with st.container(border=True):
        a, b, c = st.columns([1, 5, 1.4], vertical_alignment="center")
        d = date.fromisoformat(ev["tarih"])
        a.markdown(f"<div style='text-align:center;border:1px solid #DDE2EA;border-radius:4px;padding:4px'>"
                   f"<div style='font-size:22px;font-weight:700;color:#0B3C74'>{d.day}</div>"
                   f"<div class='kucuk'>{AYLAR[d.month-1]}</div></div>",
                   unsafe_allow_html=True)
        kont = f" · {katilan}/{ev['kontenjan']} kişi" if ev["kontenjan"] else ""
        b.markdown(f"<span class='rozet'>{e(ev['tur'])}</span> <b>{e(ev['ad'])}</b><br>"
                   f"<span class='kucuk'>{tarih_tr(d)} · {e(ev['saat'])} · {e(ev['yer'])}{kont}</span><br>"
                   f"<span style='font-size:13.5px'>{e(ev['aciklama'])}</span>", unsafe_allow_html=True)
        if k:
            if ben:
                if c.button("Katılımı iptal et", key=f"iptal_{ev['id']}", use_container_width=True):
                    yaz("DELETE FROM katilim WHERE etkinlik_id=? AND kullanici=?", (ev["id"], k["ad"]))
                    st.rerun()
            elif ev["kontenjan"] is None or katilan < ev["kontenjan"]:
                if c.button("Katılıyorum", key=f"kat_{ev['id']}", use_container_width=True, type="primary"):
                    yaz("INSERT OR IGNORE INTO katilim VALUES (?,?)", (ev["id"], k["ad"]))
                    st.rerun()
            else:
                c.caption("Kontenjan doldu")

alt_bilgi("Etkinlikler")
