import pandas as pd
import streamlit as st

from core import otopark_verisi, sayfa_basligi, alt_bilgi

sayfa_basligi("Otoparklarımız", "İSPARK otopark listesi, kapasite ve anlık doluluk", "Saha Operasyon Müdürlüğü")

veri, canli = otopark_verisi()
df = pd.DataFrame(veri)
df["lat"] = pd.to_numeric(df["lat"], errors="coerce")
df["lng"] = pd.to_numeric(df["lng"], errors="coerce")
df["capacity"] = pd.to_numeric(df.get("capacity"), errors="coerce").fillna(0).astype(int)
bos_var = canli and "emptyCapacity" in df.columns
if bos_var:
    df["emptyCapacity"] = pd.to_numeric(df["emptyCapacity"], errors="coerce").fillna(0).astype(int)
    df["doluluk"] = ((1 - df["emptyCapacity"] / df["capacity"].where(df["capacity"] > 0)) * 100).round(0)

if canli:
    st.caption("Doluluk bilgisi İBB Açık Veri İSPARK servisinden anlık alınır (5 dakikada bir yenilenir).")
else:
    st.caption("Anlık doluluk servisine ulaşılamadı; otopark listesi gösteriliyor.")

c1, c2, c3 = st.columns([1.4, 1.4, 2])
ilce = c1.multiselect("İlçe", sorted(df["district"].dropna().unique()), placeholder="Tüm ilçeler")
tip = c2.multiselect("Tip", sorted(df["parkType"].dropna().unique()), placeholder="Tüm tipler")
ara = c3.text_input("Otopark ara")
f = df.copy()
if ilce:
    f = f[f["district"].isin(ilce)]
if tip:
    f = f[f["parkType"].isin(tip)]
if ara:
    f = f[f["parkName"].str.lower().str.contains(ara.lower(), na=False)]

m = st.columns(4)
m[0].metric("Listedeki otopark", len(f))
m[1].metric("Toplam kapasite", f"{f['capacity'].sum():,}".replace(",", "."))
m[2].metric("İlçe", f["district"].nunique())
if bos_var and f["capacity"].sum():
    m[3].metric("Genel doluluk", f"%{round((1 - f['emptyCapacity'].sum() / f['capacity'].sum()) * 100)}")
else:
    m[3].metric("Kapalı otopark", int((f["parkType"] == "KAPALI OTOPARK").sum()))

st.map(f.dropna(subset=["lat", "lng"]).rename(columns={"lng": "lon"}), latitude="lat", longitude="lon",
       size=40, color="#0B3C74")

kolonlar = {"parkName": "Otopark", "district": "İlçe", "parkType": "Tip", "capacity": "Kapasite",
            "workHours": "Çalışma saatleri", "freeTime": "Ücretsiz süre (dk)"}
if bos_var:
    kolonlar.update({"emptyCapacity": "Boş yer", "doluluk": "Doluluk %"})
tablo = f[list(kolonlar)].rename(columns=kolonlar).sort_values("Otopark")
cfg = {"Doluluk %": st.column_config.ProgressColumn("Doluluk %", min_value=0, max_value=100, format="%d")} if bos_var else {}
st.dataframe(tablo, hide_index=True, use_container_width=True, column_config=cfg, height=420)
alt_bilgi("Otoparklar")
