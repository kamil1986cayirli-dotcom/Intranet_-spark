from datetime import date, timedelta

import pandas as pd
import streamlit as st

from core import q, yaz, kullanici, giris_gerekli, sayfa_basligi, alt_bilgi, simdi

sayfa_basligi("İzin İşlemleri", "İzin bakiyesi, talep ve onay", "İnsan Kaynakları Müdürlüğü")

if giris_gerekli():
    k = kullanici()
    giris = q("SELECT ise_giris FROM personel WHERE id=?", (k.get("id"),), tek=True) if k.get("id") else None
    kidem = (date.today() - date.fromisoformat(giris["ise_giris"])).days / 365.25 if giris else 1
    HAK = 0.0 if kidem < 1 else (14.0 if kidem < 5 else (20.0 if kidem < 15 else 26.0))
    kullanilan = q("SELECT COALESCE(SUM(gun),0) s FROM izinler WHERE personel=? AND tur='Yıllık İzin' "
                   "AND durum!='Reddedildi'", (k["ad"],), tek=True)["s"]
    m = st.columns(4)
    m[0].metric(f"Yıllık izin hakkı ({date.today().year})", f"{HAK:g} gün", help=f"Kıdem: {kidem:.1f} yıl (1-5 yıl 14, 5-15 yıl 20, 15+ yıl 26 gün)")
    m[1].metric("Kullanılan / talep edilen", f"{kullanilan:g} gün")
    m[2].metric("Kalan", f"{HAK - kullanilan:g} gün")
    m[3].metric(f"Devreden ({date.today().year - 1})", "3 gün")

    ekip = q("SELECT ad FROM personel WHERE yonetici_id=?", (k["id"],)) if k.get("id") else []
    sekmeler = ["Yeni izin talebi", "Taleplerim"] + (["Ekibimin talepleri"] if ekip else [])
    tabs = st.tabs(sekmeler)

    with tabs[0]:
        with st.form("izin", clear_on_submit=True):
            c1, c2, c3 = st.columns(3)
            tur = c1.selectbox("İzin türü", ["Yıllık İzin", "Mazeret İzni", "Ücretsiz İzin", "Babalık İzni",
                                             "Evlilik İzni", "Ölüm İzni", "Rapor (sağlık)"])
            bas = c2.date_input("Başlangıç", date.today() + timedelta(days=1), format="DD.MM.YYYY")
            bit = c3.date_input("Bitiş (dahil)", date.today() + timedelta(days=1), format="DD.MM.YYYY")
            c4, c5 = st.columns([1, 2])
            vekil = c4.text_input("Vekil", placeholder="Yerinize bakacak kişi")
            aciklama = c5.text_input("Açıklama")
            if st.form_submit_button("Talebi gönder", type="primary"):
                if bit < bas:
                    st.error("Bitiş tarihi başlangıçtan önce olamaz.")
                else:
                    gun = sum(1 for i in range((bit - bas).days + 1) if (bas + timedelta(days=i)).weekday() < 5)
                    if tur == "Yıllık İzin" and gun > HAK - kullanilan:
                        st.error(f"Kalan izin hakkınız ({HAK - kullanilan:g} gün) yetersiz.")
                    else:
                        yaz("INSERT INTO izinler (personel,tur,baslangic,bitis,gun,vekil,aciklama,tarih) "
                            "VALUES (?,?,?,?,?,?,?,?)",
                            (k["ad"], tur, bas.isoformat(), bit.isoformat(), gun, vekil, aciklama, simdi()))
                        yon = q("SELECT y.ad FROM personel p JOIN personel y ON p.yonetici_id=y.id WHERE p.id=?",
                                (k.get("id"),), tek=True)
                        st.success(f"{gun:g} iş günlük talebiniz "
                                   f"{'**' + yon['ad'] + '** onayına' if yon else 'yöneticinizin onayına'} gönderildi.")
        st.caption("Sistem erişimi olmayan saha personeli için kâğıt form: İK-FR-02 (İnsan Kaynakları Müdürlüğü'nden temin edilir).")

    with tabs[1]:
        df = pd.DataFrame([dict(r) for r in q(
            "SELECT tur, baslangic, bitis, gun, vekil, durum, tarih FROM izinler WHERE personel=? ORDER BY id DESC",
            (k["ad"],))])
        if df.empty:
            st.caption("Henüz izin talebiniz yok.")
        else:
            df.columns = ["Tür", "Başlangıç", "Bitiş", "İş günü", "Vekil", "Durum", "Talep tarihi"]
            st.dataframe(df, hide_index=True, use_container_width=True)

    if ekip:
        with tabs[2]:
            adlar = [x["ad"] for x in ekip]
            bekleyen = q(f"SELECT * FROM izinler WHERE durum='Onay Bekliyor' AND personel IN "
                         f"({','.join('?' * len(adlar))}) ORDER BY id", adlar)
            if not bekleyen:
                st.caption("Onay bekleyen talep yok. (Test için ekibinizden biri adına giriş yapıp talep oluşturabilirsiniz.)")
            for iz in bekleyen:
                with st.container(border=True):
                    a, b, c = st.columns([4, 1, 1], vertical_alignment="center")
                    a.markdown(f"**{iz['personel']}** · {iz['tur']} · {iz['baslangic']} → {iz['bitis']} "
                               f"({iz['gun']:g} gün)  \n<span class='kucuk'>Vekil: {iz['vekil'] or '—'} · "
                               f"{iz['aciklama'] or ''}</span>", unsafe_allow_html=True)
                    if b.button("Onayla", key=f"on_{iz['id']}", type="primary", use_container_width=True):
                        yaz("UPDATE izinler SET durum='Onaylandı' WHERE id=?", (iz["id"],)); st.rerun()
                    if c.button("Reddet", key=f"red_{iz['id']}", use_container_width=True):
                        yaz("UPDATE izinler SET durum='Reddedildi' WHERE id=?", (iz["id"],)); st.rerun()

alt_bilgi("İzin")
