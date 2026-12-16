"""Yönetim paneli: öneri, fikir ve şikâyetlerin yönlendirilmesi, yanıtlanması ve raporlanması."""
from datetime import date

import pandas as pd
import streamlit as st

from core import q, db, simdi, e

DURUMLAR = ["Alındı", "Değerlendiriliyor", "Kabul edildi", "Uygulamaya alındı", "Uygulandı", "Reddedildi", "Kapatıldı"]
SORUMLULAR = ["", "İnsan Kaynakları", "Bilgi Sistemleri", "Saha Operasyon", "İdari İşler", "Mali İşler", "Satın Alma",
              "Hukuk", "Kurumsal İletişim", "Müşteri Hizmetleri", "Teknik İşler", "İş Sağlığı ve Güvenliği",
              "Genel Müdürlük"]


def oneri_yonetimi():
    df = pd.DataFrame([dict(r) for r in q(
        "SELECT o.*, (SELECT COUNT(*) FROM oneri_destek d WHERE d.oneri_id=o.id) destek FROM oneriler o ORDER BY o.id DESC")])
    if df.empty:
        st.caption("Henüz gönderi yok.")
        return
    for kol in ("sorumlu", "cevap", "gonderen", "fayda"):
        df[kol] = df[kol].fillna("")

    acik = df[~df["durum"].isin(["Uygulandı", "Reddedildi", "Kapatıldı"])]
    yanitsiz = df[df["cevap"] == ""]
    gec = yanitsiz[pd.to_datetime(yanitsiz["tarih"]) < pd.Timestamp(date.today()) - pd.Timedelta(days=3)]
    m = st.columns(4)
    m[0].metric("Açık gönderi", len(acik))
    m[1].metric("Yanıt bekleyen", len(yanitsiz))
    m[2].metric("3 iş gününü aşan", len(gec), help="3 günden uzun süredir yanıtsız kalan gönderiler")
    m[3].metric("Şikâyet oranı", f"%{round((df['tur'] == 'Şikâyet').mean() * 100)}")

    c1, c2 = st.columns(2)
    with c1:
        st.markdown("**Konu alanına göre**")
        st.bar_chart(df["alan"].value_counts(), horizontal=True, color="#004B81")
    with c2:
        st.markdown("**Türe ve duruma göre**")
        st.dataframe(pd.crosstab(df["tur"], df["durum"]), use_container_width=True)

    st.markdown("**Gönderileri yönlendir ve yanıtla**")
    f1, f2, f3 = st.columns(3)
    f_tur = f1.multiselect("Tür", sorted(df["tur"].unique()), placeholder="Tümü", key="yo_tur")
    f_durum = f2.multiselect("Durum", DURUMLAR, default=["Alındı", "Değerlendiriliyor"], key="yo_durum")
    f_alan = f3.multiselect("Konu alanı", sorted(df["alan"].unique()), placeholder="Tümü", key="yo_alan")
    g = df.copy()
    if f_tur:
        g = g[g["tur"].isin(f_tur)]
    if f_durum:
        g = g[g["durum"].isin(f_durum)]
    if f_alan:
        g = g[g["alan"].isin(f_alan)]
    # Kimlik gösterimi: anonim hiç; gizli yalnızca İK yetkilisine (bu panel İK yetkisidir) işaretli
    g["kimlik"] = g.apply(lambda r: "(anonim)" if r["gizlilik"] == "Anonim"
                          else (f"{r['gonderen']} · gizli" if r["gizlilik"].startswith("Gizli") else r["gonderen"]), axis=1)
    kol = ["id", "takip_kodu", "tur", "alan", "baslik", "metin", "kimlik", "destek", "tarih", "sorumlu", "durum",
           "cevap", "panoda"]
    duz = st.data_editor(
        g[kol], hide_index=True, use_container_width=True, key="oneri_editor",
        disabled=[c for c in kol if c not in ("sorumlu", "durum", "cevap", "panoda")],
        column_config={
            "durum": st.column_config.SelectboxColumn("Durum", options=DURUMLAR),
            "sorumlu": st.column_config.SelectboxColumn("Sorumlu birim", options=SORUMLULAR),
            "cevap": st.column_config.TextColumn("Yanıt (gönderene ve panoda görünür)", width="large"),
            "panoda": st.column_config.CheckboxColumn("Panoda"),
            "metin": st.column_config.TextColumn("Açıklama", width="medium"),
            "takip_kodu": "Takip kodu", "tur": "Tür", "alan": "Alan", "baslik": "Başlık", "kimlik": "Gönderen",
            "destek": "Destek", "tarih": "Tarih"})
    a, b = st.columns([1, 4])
    if a.button("Kaydet", type="primary", key="oneri_kaydet"):
        con = db()
        for r in duz.itertuples():
            eski = df[df["id"] == r.id].iloc[0]
            degisti = (r.durum != eski["durum"] or (r.cevap or "") != (eski["cevap"] or "")
                       or (r.sorumlu or "") != (eski["sorumlu"] or "") or int(r.panoda) != int(eski["panoda"]))
            if degisti:
                panoda = int(r.panoda) if eski["tur"] in ("Fikir", "Öneri") else 0   # şikâyet panoya çıkamaz
                con.execute("UPDATE oneriler SET durum=?, sorumlu=?, cevap=?, panoda=?, guncelleme=? WHERE id=?",
                            (r.durum, r.sorumlu, r.cevap, panoda, simdi(), r.id))
        con.commit()
        con.close()
        st.success("Kaydedildi. Yanıtlar gönderenin ekranında ve (fikir/önerilerde) panoda görünür.")
        st.rerun()
    disa = df.copy()
    disa.loc[disa["gizlilik"] == "Anonim", "gonderen"] = ""
    b.download_button("Tümünü CSV olarak indir", disa.to_csv(index=False).encode("utf-8-sig"),
                      "oneri_fikir_sikayet.csv", key="oneri_csv")
    st.caption("Şikâyetler fikir panosunda yayımlanamaz. Gizli gönderilerde kimlik yalnızca İK yetkilileriyle paylaşılmalıdır.")
