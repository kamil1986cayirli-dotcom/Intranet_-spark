import streamlit as st

from core import q, sayfa_basligi, alt_bilgi, e

sayfa_basligi("Organizasyon Şeması", "Yönetim yapısı ve birimler", "İnsan Kaynakları Müdürlüğü")

kisiler = q("SELECT * FROM personel")
birimler = sorted({p["birim"] for p in kisiler})
secim = st.selectbox("Gösterilecek yapı", ["Üst yönetim ve müdürlükler"] + birimler)

if secim == "Üst yönetim ve müdürlükler":
    goster = [p for p in kisiler if p["id"] in (1, 2, 3) or p["yonetici_id"] in (1, 2, 3)]
else:
    ids = {p["id"] for p in kisiler if p["birim"] == secim}
    yon = {p["yonetici_id"] for p in kisiler if p["id"] in ids} - ids - {None}
    goster = [p for p in kisiler if p["id"] in ids or p["id"] in yon]

ids = {p["id"] for p in goster}
satirlar = ['digraph G { rankdir=TB; splines=ortho; nodesep=0.25; ranksep=0.45;',
            'node [shape=box, style="rounded,filled", fillcolor="#FFFFFF", color="#0B3C74", '
            'fontname="Helvetica", fontsize=10, margin="0.15,0.06"]; edge [color="#8A97AB", arrowhead=none];']
for p in goster:
    renk = '#0B3C74' if p["id"] == 1 else ('#E6ECF4' if "Genel Müdür Yardımcısı" in p["unvan"] else '#FFFFFF')
    yazi = '#FFFFFF' if p["id"] == 1 else '#1F2733'
    etiket = f'{p["ad"]}\\n{p["unvan"]}'.replace('"', "'")
    satirlar.append(f'n{p["id"]} [label="{etiket}", fillcolor="{renk}", fontcolor="{yazi}"];')
for p in goster:
    if p["yonetici_id"] in ids:
        satirlar.append(f'n{p["yonetici_id"]} -> n{p["id"]};')
satirlar.append("}")
st.graphviz_chart("\n".join(satirlar), use_container_width=True)

if secim != "Üst yönetim ve müdürlükler":
    st.markdown("**Birim çalışanları**")
    for p in sorted(goster, key=lambda x: x["id"]):
        if p["birim"] == secim:
            st.markdown(f"<div class='liste-satir'>{e(p['ad'])} · <span class='kucuk'>{e(p['unvan'])} · "
                        f"Dahili {e(p['dahili'])}</span></div>", unsafe_allow_html=True)

alt_bilgi("Organizasyon")
