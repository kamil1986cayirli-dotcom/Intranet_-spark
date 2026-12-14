import hmac
from datetime import date, timedelta

import pandas as pd
import streamlit as st

from core import q, yaz, db, sayfa_basligi, simdi, tarih_tr

sayfa_basligi("İçerik ve Talep Yönetimi", "İK, Kurumsal İletişim ve Bilgi Sistemleri yöneticileri için")


def sifre():
    try:
        return st.secrets["ADMIN_PASSWORD"]
    except Exception:
        return None


if not st.session_state.get("yonetici"):
    if sifre() is None:
        st.warning("Yönetici şifresi tanımlı değil. Streamlit Cloud > Settings > Secrets alanına "
                   "`ADMIN_PASSWORD = \"...\"` ekleyiniz.")
        st.stop()
    s = st.text_input("Yönetici şifresi", type="password")
    if s:
        if hmac.compare_digest(s, sifre()):
            st.session_state["yonetici"] = True
            st.rerun()
        st.error("Şifre hatalı.")
    st.stop()

t = st.tabs(["Kullanım ve arama", "İçerik yayınla", "İçerik güncelliği", "Talepler", "Öneri / şikâyet",
             "Sayfa geri bildirimleri", "Etkinlik ve ilanlar"])

# 1) Ölçümleme
with t[0]:
    olc = pd.DataFrame([dict(r) for r in q("SELECT * FROM olcum")])
    if olc.empty:
        st.caption("Henüz kullanım verisi yok.")
    else:
        sayfa = olc[olc["tur"] == "sayfa"]
        arama = olc[olc["tur"] == "arama"]
        m = st.columns(4)
        m[0].metric("Sayfa görüntüleme", len(sayfa))
        m[1].metric("Tekil kullanıcı", sayfa["kullanici"].nunique())
        m[2].metric("Arama sayısı", len(arama))
        basari = round((arama["sonuc"] > 0).mean() * 100) if len(arama) else 0
        m[3].metric("Arama başarı oranı", f"%{basari}", help="En az bir sonuç dönen aramaların oranı")
        c1, c2 = st.columns(2)
        with c1:
            st.markdown("**En çok ziyaret edilen sayfalar**")
            st.bar_chart(sayfa["deger"].value_counts().head(10), horizontal=True, color="#0B3C74")
        with c2:
            st.markdown("**Sonuç bulunamayan aramalar** (içerik eksiği)")
            bos = arama[arama["sonuc"] == 0]["deger"].value_counts().reset_index()
            bos.columns = ["Aranan ifade", "Adet"]
            st.dataframe(bos, hide_index=True, use_container_width=True)
            st.markdown("**En çok arananlar**")
            en = arama["deger"].str.lower().value_counts().head(10).reset_index()
            en.columns = ["Aranan ifade", "Adet"]
            st.dataframe(en, hide_index=True, use_container_width=True)

# 2) İçerik yayınla
with t[1]:
    with st.form("icerik", clear_on_submit=True):
        c1, c2, c3 = st.columns(3)
        tur = c1.selectbox("Tür", ["Duyuru", "Haber"])
        kat = c2.selectbox("Kategori", ["Genel", "Yönetimden", "İnsan Kaynakları", "İdari İşler", "Bilgi Sistemleri",
                                        "Saha", "Projeler", "Sosyal"])
        birim = c3.text_input("Yayınlayan birim", "Kurumsal İletişim")
        baslik = st.text_input("Başlık (açık ve tarihli olsun)")
        ozet = st.text_input("Kısa özet (listede görünür)")
        metin = st.text_area("Metin (Markdown desteklenir: - madde, **kalın**)", height=160)
        c4, c5, c6, c7 = st.columns(4)
        sorumlu = c4.text_input("İçerik sorumlusu")
        gg = c5.date_input("Gözden geçirme tarihi", date.today() + timedelta(days=90), format="DD.MM.YYYY")
        onemli = c6.checkbox("Önemli")
        onay = c7.checkbox("Okuma onayı iste")
        if st.form_submit_button("Yayınla", type="primary"):
            if not (baslik.strip() and sorumlu.strip()):
                st.error("Başlık ve içerik sorumlusu zorunludur.")
            else:
                yaz("INSERT INTO icerik (tur,baslik,ozet,metin,kategori,birim,sorumlu,onemli,okuma_onayi,yayin,"
                    "gozden_gecirme) VALUES (?,?,?,?,?,?,?,?,?,?,?)",
                    (tur, baslik, ozet or baslik, metin, kat, birim, sorumlu, int(onemli), int(onay), simdi(),
                     gg.isoformat()))
                st.success("Yayınlandı.")
    icerik = q("SELECT id, tur, baslik, yayin FROM icerik ORDER BY id DESC")
    sec = st.selectbox("Yayından kaldır", ["—"] + [f"{r['id']} · {r['tur']} · {r['baslik']}" for r in icerik])
    if sec != "—" and st.button("Seçili içeriği kaldır"):
        yaz("DELETE FROM icerik WHERE id=?", (int(sec.split(" · ")[0]),))
        st.rerun()

# 3) İçerik güncelliği (NN/g: güvenilir içerik — tarih ve sahibi belli, eskiyen içerik ayıklanır)
with t[2]:
    bugun = date.today().isoformat()
    ic = [dict(r, Kaynak="Haber/Duyuru") for r in q("SELECT baslik AS Ad, sorumlu AS Sahibi, gozden_gecirme FROM icerik")]
    bl = [dict(r, Kaynak="Belge") for r in q("SELECT kod || ' ' || ad AS Ad, sahibi AS Sahibi, gozden_gecirme FROM belgeler")]
    df = pd.DataFrame(ic + bl)
    df["Durum"] = df["gozden_gecirme"].apply(lambda x: "Süresi geçti" if x < bugun else
                                             ("30 gün içinde" if x < (date.today() + timedelta(days=30)).isoformat() else "Güncel"))
    df = df.rename(columns={"gozden_gecirme": "Gözden geçirme"}).sort_values("Gözden geçirme")
    m = st.columns(3)
    m[0].metric("Süresi geçen", int((df["Durum"] == "Süresi geçti").sum()))
    m[1].metric("30 gün içinde", int((df["Durum"] == "30 gün içinde").sum()))
    m[2].metric("Güncel", int((df["Durum"] == "Güncel").sum()))
    st.dataframe(df[["Durum", "Kaynak", "Ad", "Sahibi", "Gözden geçirme"]], hide_index=True, use_container_width=True)
    bayrak = q("SELECT sayfa, metin, gonderen, tarih FROM geri_bildirim WHERE tur='Bilgi güncel değil' ORDER BY id DESC")
    if bayrak:
        st.markdown("**Çalışanların 'güncel değil' bildirimleri**")
        st.dataframe(pd.DataFrame([dict(r) for r in bayrak]), hide_index=True, use_container_width=True)


def durum_editor(kanal_sql, params, durumlar, anahtar):
    rows = [dict(r) for r in q(f"SELECT * FROM talepler WHERE {kanal_sql} ORDER BY id DESC", params)]
    if not rows:
        st.caption("Kayıt yok.")
        return
    df = pd.DataFrame(rows)
    df.loc[df["anonim"] == 1, "gonderen"] = "(anonim)"
    kol = ["id", "kanal", "tur", "konu", "metin", "oncelik", "gonderen", "tarih", "durum", "cevap"]
    duz = st.data_editor(df[kol], hide_index=True, use_container_width=True, key=anahtar,
                         disabled=[c for c in kol if c not in ("durum", "cevap")],
                         column_config={"durum": st.column_config.SelectboxColumn("durum", options=durumlar),
                                        "cevap": st.column_config.TextColumn("yanıt")})
    c1, c2 = st.columns([1, 4])
    if c1.button("Kaydet", key=f"k_{anahtar}", type="primary"):
        con = db()
        for r in duz.itertuples():
            con.execute("UPDATE talepler SET durum=?, cevap=?, guncelleme=? WHERE id=?",
                        (r.durum, r.cevap, simdi(), r.id))
        con.commit(); con.close()
        st.success("Güncellendi; çalışanlar yanıtı kendi ekranında görür.")
    c2.download_button("CSV indir", df.to_csv(index=False).encode("utf-8-sig"), f"{anahtar}.csv", key=f"d_{anahtar}")


with t[3]:
    st.markdown("**Bilgi Sistemleri, İdari İşler, İSG ve İK belge talepleri**")
    durum_editor("kanal!='Öneri/Şikâyet'", (), ["Alındı", "İşlemde", "Bilgi bekleniyor", "Çözüldü", "Kapatıldı"], "talep_ed")
    st.markdown("**İzin talepleri**")
    iz = pd.DataFrame([dict(r) for r in q("SELECT * FROM izinler ORDER BY id DESC")])
    if iz.empty:
        st.caption("Kayıt yok.")
    else:
        st.dataframe(iz, hide_index=True, use_container_width=True)
with t[4]:
    durum_editor("kanal='Öneri/Şikâyet'", (), ["Alındı", "İnceleniyor", "Çözüldü", "Kapatıldı"], "oneri_ed")
with t[5]:
    gb = pd.DataFrame([dict(r) for r in q("SELECT sayfa, tur, puan, metin, gonderen, tarih FROM geri_bildirim ORDER BY id DESC")])
    if gb.empty:
        st.caption("Henüz geri bildirim yok.")
    else:
        m = st.columns(3)
        m[0].metric("Geri bildirim", len(gb))
        m[1].metric("Ortalama puan", f"{gb['puan'].mean():.1f} / 5")
        m[2].metric("Hata bildirimi", int((gb["tur"] == "Hata / çalışmıyor").sum()))
        st.dataframe(gb, hide_index=True, use_container_width=True)
        st.download_button("CSV indir", gb.to_csv(index=False).encode("utf-8-sig"), "geri_bildirim.csv")
with t[6]:
    c1, c2 = st.columns(2)
    with c1:
        st.markdown("**Etkinlik katılımları**")
        st.dataframe(pd.DataFrame([dict(r) for r in q(
            "SELECT e.ad AS Etkinlik, e.tarih AS Tarih, COUNT(k.kullanici) AS Katılımcı FROM etkinlikler e "
            "LEFT JOIN katilim k ON k.etkinlik_id=e.id GROUP BY e.id ORDER BY e.tarih")]),
            hide_index=True, use_container_width=True)
    with c2:
        st.markdown("**İlan ve eğitim başvuruları**")
        st.dataframe(pd.DataFrame([dict(r) for r in q(
            "SELECT i.baslik AS İlan, b.kullanici AS Başvuran, b.not_ AS Not_, b.tarih AS Tarih FROM basvurular b "
            "JOIN ilanlar i ON i.id=b.ilan_id ORDER BY b.tarih DESC")]), hide_index=True, use_container_width=True)
