import json

import pandas as pd
import streamlit as st

from core import q, yaz, kullanici, sayfa_basligi, alt_bilgi, tarih_tr

sayfa_basligi("Anketler", "Görüşünüzü paylaşın; sonuçlar oy verdikten sonra görünür", "Kurumsal İletişim Müdürlüğü")
k = kullanici()

for a in q("SELECT * FROM anketler WHERE aktif=1 ORDER BY id"):
    secenekler = json.loads(a["secenekler"])
    with st.container(border=True):
        st.markdown(f"**{a['soru']}**  \n<span class='kucuk'>Son gün: {tarih_tr(a['bitis'], False)}</span>",
                    unsafe_allow_html=True)
        oy = q("SELECT secim FROM oylar WHERE anket_id=? AND kullanici=?", (a["id"], k["ad"]), tek=True) if k else None
        if oy or not k:
            sayim = {s: 0 for s in secenekler}
            for r in q("SELECT secim, COUNT(*) n FROM oylar WHERE anket_id=? GROUP BY secim", (a["id"],)):
                sayim[r["secim"]] = r["n"]
            toplam = sum(sayim.values()) or 1
            df = pd.DataFrame({"Seçenek": list(sayim), "Oy": list(sayim.values()),
                               "Oran": [round(v * 100 / toplam) for v in sayim.values()]})
            if k:
                st.dataframe(df, hide_index=True, use_container_width=True,
                             column_config={"Oran": st.column_config.ProgressColumn("Oran %", min_value=0,
                                                                                    max_value=100, format="%d")})
                st.caption(f"Oyunuz: {oy['secim']} · Toplam {sum(sayim.values())} oy")
            else:
                st.caption("Oy vermek ve sonuçları görmek için giriş yapınız.")
        else:
            secim = st.radio("Seçiminiz", secenekler, key=f"an_{a['id']}", label_visibility="collapsed")
            if st.button("Oy ver", key=f"oy_{a['id']}", type="primary"):
                yaz("INSERT OR IGNORE INTO oylar VALUES (?,?,?)", (a["id"], k["ad"], secim))
                st.rerun()

alt_bilgi("Anketler")
