import json
from datetime import date, datetime, timedelta

import streamlit as st

from core import (q, yaz, e, tr_upper, kullanici, kad, hava_durumu, WMO, GUNLER, AYLAR, tarih_tr, olc, alt_bilgi,
                  haber_bandi, ispark_haberleri)
from uygulamalar import UYGULAMALAR, url

KISA_GUN = ["Pzt", "Sal", "Çar", "Per", "Cum", "Cmt", "Paz"]
olc("sayfa", "Ana Sayfa")
k = kullanici()
bugun = date.today()


def icerik_ac(iid):
    st.session_state["icerik_id"] = iid
    st.switch_page("views/haberler.py")


# --- Karşılama bandı (slider yerine: kişisel selam + arama) ---
h = hava_durumu()
saat = datetime.now().hour
selam = "Günaydın" if 5 <= saat < 12 else ("İyi günler" if saat < 18 else "İyi akşamlar")
hava_txt = (f" · İstanbul {round(h['current']['temperature_2m'])}°C {WMO.get(h['current']['weather_code'], '').lower()}"
            if h else "")
with st.container(key="karsilama"):
    c1, c2 = st.columns([1.35, 1], vertical_alignment="center")
    c1.markdown(f"<div style='font-size:21px;font-weight:700'>{selam}{', ' + e(k['ad'].split()[0]) if k else ''}</div>"
                f"<div style='font-size:13px;opacity:.88'>{tarih_tr(bugun)}{hava_txt}</div>", unsafe_allow_html=True)
    with c2.form("karsilama_arama", border=False):
        a1, a2 = st.columns([4, 1])
        terim = a1.text_input("Ara", placeholder="Kişi, uygulama, duyuru, fikir ara…", label_visibility="collapsed")
        if a2.form_submit_button("ARA", use_container_width=True) and terim.strip():
            st.session_state["arama_terimi"] = terim.strip()
            st.switch_page("views/arama.py")

# --- Hızlı erişim kutuları (sitedeki Online Ödeme / Otoparklarımız şeridi) ---
with st.container(key="kutular"):
    cols = st.columns(5, gap=None)
    kutular = [("İzin talebi", "views/izin.py", ":material/event_available:"),
               ("Bordro ve belgeler", "views/bordro.py", ":material/description:"),
               ("Fikir ve öneri", "views/oneri.py", ":material/lightbulb:"),
               ("Personel rehberi", "views/rehber.py", ":material/groups:"),
               ("Otopark doluluk", "views/otoparklar.py", ":material/local_parking:")]
    for col, (ad, hedef, ikon) in zip(cols, kutular):
        col.page_link(hedef, label=tr_upper(ad), icon=ikon, use_container_width=True)

haber_bandi()

sol, sag = st.columns([2.3, 1], gap="large")

with sol:
    if k:
        bekleyen = q("SELECT id, baslik FROM icerik WHERE okuma_onayi=1 AND id NOT IN "
                     "(SELECT icerik_id FROM okundu WHERE kullanici=?) ORDER BY id DESC", (k["ad"],))
        if bekleyen:
            with st.container(border=True):
                st.markdown(f"<b style='color:#B71C1C'>Okumanız gereken {len(bekleyen)} duyuru var</b>",
                            unsafe_allow_html=True)
                for b in bekleyen:
                    x1, x2 = st.columns([5, 1], vertical_alignment="center")
                    x1.markdown(f"<div class='liste-satir'>{e(b['baslik'])}</div>", unsafe_allow_html=True)
                    if x2.button("Oku", key=f"oku_{b['id']}", use_container_width=True):
                        icerik_ac(b["id"])

    t_duy, t_hab, t_isp, t_etk = st.tabs(["Duyurular", "Kurumdan haberler", "İSPARK'tan haberler", "Etkinlikler"])

    def kart_izgara(liste, anahtar):
        cols = st.columns(2)
        for i, c in enumerate(liste):
            with cols[i % 2]:
                sinif = "skart onemli" if c["onemli"] else "skart"
                ozet = c["ozet"][:110] + ("…" if len(c["ozet"]) > 110 else "")
                st.markdown(f"<div class='{sinif}'><h4>{e(tr_upper(c['baslik']))}</h4>"
                            f"<div style='font-size:13px;color:#333'>{e(ozet)}</div>"
                            f"<div class='meta' style='margin-top:6px'>{e(c['birim'])} · {tarih_tr(c['yayin'], False)}</div></div>",
                            unsafe_allow_html=True)
                if st.button("Devamını oku", key=f"{anahtar}_{c['id']}"):
                    icerik_ac(c["id"])

    with t_duy:
        kart_izgara(q("SELECT * FROM icerik WHERE tur='Duyuru' ORDER BY onemli DESC, yayin DESC LIMIT 4"), "d")
        st.page_link("views/haberler.py", label="TÜM DUYURULAR →")
    with t_hab:
        kart_izgara(q("SELECT * FROM icerik WHERE tur='Haber' ORDER BY yayin DESC LIMIT 4"), "h")
        st.page_link("views/haberler.py", label="TÜM HABERLER →")
    with t_isp:
        st.caption("ispark.istanbul'da yayımlanan güncel haberler")
        cols = st.columns(2)
        for i, (baslik, link, tarih) in enumerate(ispark_haberleri()):
            cols[i % 2].markdown(f"<div class='skart'><h4><a href='{e(link)}' target='_blank'>{e(tr_upper(baslik))}</a></h4>"
                                 f"<div class='meta'>{e(tarih)}{' · ' if tarih else ''}ispark.istanbul ↗</div></div>",
                                 unsafe_allow_html=True)
        st.markdown("<div class='sari-buton' style='text-align:center'>"
                    "<a href='https://ispark.istanbul/kategori/haberler/' target='_blank'>TÜM HABERLER</a></div>",
                    unsafe_allow_html=True)
    with t_etk:
        for ev in q("SELECT * FROM etkinlikler WHERE tarih>=? ORDER BY tarih LIMIT 5", (bugun.isoformat(),)):
            g = date.fromisoformat(ev["tarih"])
            st.markdown(f"<div class='liste-satir'><b style='color:#004B81'>{g.day} {AYLAR[g.month-1]}</b> · "
                        f"{e(ev['ad'])}<br><span class='kucuk'>{GUNLER[g.weekday()]} · {e(ev['saat'])} · {e(ev['yer'])}"
                        f"</span></div>", unsafe_allow_html=True)
        st.page_link("views/etkinlikler.py", label="TAKVİM VE KATILIM →")

    a = q("SELECT * FROM anketler WHERE aktif=1 ORDER BY id LIMIT 1", tek=True)
    if a:
        st.markdown("<div class='bolum'>ANKET</div>", unsafe_allow_html=True)
        st.markdown(f"**{a['soru']}**")
        oy = q("SELECT secim FROM oylar WHERE anket_id=? AND kullanici=?", (a["id"], kad()), tek=True) if k else None
        if oy:
            st.caption(f"Oyunuz: {oy['secim']}")
            st.page_link("views/anketler.py", label="Sonuçları gör →")
        elif k:
            secim = st.radio("Seçiminiz", json.loads(a["secenekler"]), label_visibility="collapsed",
                             horizontal=True, key="ana_anket")
            if st.button("Oy ver"):
                yaz("INSERT OR IGNORE INTO oylar VALUES (?,?,?)", (a["id"], k["ad"], secim))
                st.rerun()
        else:
            st.caption("Oy vermek için sağ üstten giriş yapınız.")

with sag:
    if k:
        satirlar = []
        if k.get("id"):
            ekip = q("SELECT COUNT(*) n FROM izinler WHERE durum='Onay Bekliyor' AND personel IN "
                     "(SELECT ad FROM personel WHERE yonetici_id=?)", (k["id"],), tek=True)["n"]
            if ekip:
                satirlar.append(f"<b>{ekip} izin talebi onayınızı bekliyor</b>")
        okunmamis = q("SELECT COUNT(*) n FROM icerik WHERE okuma_onayi=1 AND id NOT IN "
                      "(SELECT icerik_id FROM okundu WHERE kullanici=?)", (k["ad"],), tek=True)["n"]
        if okunmamis:
            satirlar.append(f"{okunmamis} duyuru okuma onayı bekliyor")
        for iz in q("SELECT * FROM izinler WHERE personel=? AND durum='Onay Bekliyor'", (k["ad"],)):
            satirlar.append(f"İzin talebiniz ({iz['baslangic']}) <span class='rozet turuncu'>onayda</span>")
        for t in q("SELECT * FROM talepler WHERE gonderen=? AND durum NOT IN ('Çözüldü','Kapatıldı') "
                   "ORDER BY id DESC LIMIT 3", (k["ad"],)):
            satirlar.append(f"TL-{t['id']:05d} {e(t['konu'])} <span class='rozet'>{e(t['durum'])}</span>")
        for o in q("SELECT * FROM oneriler WHERE gonderen=? AND durum NOT IN ('Uygulandı','Reddedildi','Kapatıldı') "
                   "ORDER BY id DESC LIMIT 3", (k["ad"],)):
            satirlar.append(f"{e(o['tur'])}: {e(o['baslik'])} <span class='rozet'>{e(o['durum'])}</span>")
        icerik = "".join(f"<div class='liste-satir'>{s}</div>" for s in satirlar) or \
            "<div class='kucuk'>Bekleyen işiniz yok.</div>"
        st.markdown(f"<div class='kutu'><div class='baslik'>BEKLEYEN İŞLERİM</div>{icerik}</div>", unsafe_allow_html=True)

    favs = [r["uygulama"] for r in q("SELECT uygulama FROM favoriler WHERE kullanici=?", (kad(),))] if k else []
    liste = [u for u in UYGULAMALAR if u[0] in favs] if favs else \
        [u for u in UYGULAMALAR if u[0] in ("Kurumsal E-posta", "Elektronik Belge Yönetimi (EBYS)", "İK Portalı",
                                            "QlikView Raporlar", "Saha Yönetimi", "BT Destek Talebi")]
    linkler = " · ".join(f"<a href='{url(u[0])}' target='_blank' style='color:#222'>"
                         f"{'EBYS' if 'EBYS' in u[0] else e(u[0])}</a>" for u in liste)
    st.markdown(f"<div class='kutu'><div class='baslik'>{'FAVORİ UYGULAMALARIM' if favs else 'SIK KULLANILAN UYGULAMALAR'}"
                f"</div><div style='font-size:13px;line-height:1.9'>{linkler}</div></div>", unsafe_allow_html=True)
    st.page_link("views/uygulama_sayfasi.py", label="Tüm uygulamalar ve favori düzenle →")

    if h:
        g = h["daily"]
        gunler = "".join(
            f"<div style='flex:1;text-align:center;font-size:11.5px'><b>{KISA_GUN[date.fromisoformat(g['time'][i]).weekday()]}</b><br>"
            f"{WMO.get(g['weather_code'][i], '')}<br>{round(g['temperature_2m_max'][i])}° / {round(g['temperature_2m_min'][i])}°</div>"
            for i in range(1, 4))
        st.markdown(f"<div class='kutu'><div class='baslik'>İSTANBUL HAVA DURUMU</div>"
                    f"<div style='font-size:24px;font-weight:700;color:#004B81'>{round(h['current']['temperature_2m'])}°C "
                    f"<span style='font-size:13px;font-weight:500;color:#333'>{WMO.get(h['current']['weather_code'], '')}</span></div>"
                    f"<div style='display:flex;margin-top:6px'>{gunler}</div></div>", unsafe_allow_html=True)

    dg = []
    for p in q("SELECT ad, birim, dogum_gun FROM personel"):
        try:
            d = date(bugun.year, int(p["dogum_gun"][:2]), int(p["dogum_gun"][3:5]))
        except ValueError:
            continue
        fark = (d - bugun).days
        if 0 <= fark <= 7:
            etiket = "bugün" if fark == 0 else f"{d.day} {AYLAR[d.month - 1]}"
            dg.append((fark, f"{e(p['ad'])} <span class='kucuk'>({etiket})</span>"))
    yeni = q("SELECT ad, unvan FROM personel WHERE ise_giris>=? ORDER BY ise_giris DESC",
             ((bugun - timedelta(days=30)).isoformat(),))
    menu = ["Mercimek çorbası · Orman kebabı · Pirinç pilavı · Ayran",
            "Ezogelin çorbası · Tavuk sote · Bulgur pilavı · Salata",
            "Yayla çorbası · Kuru fasulye · Pilav · Turşu",
            "Domates çorbası · Izgara köfte · Patates püresi · Sütlaç",
            "Tarhana çorbası · Fırın balık · Roka salatası · Helva",
            "Hafta sonu yemekhane kapalıdır", "Hafta sonu yemekhane kapalıdır"]
    parca = ""
    if dg:
        parca += "<b>Doğum günleri</b><br>" + "<br>".join(s for _, s in sorted(dg)) + "<br><br>"
    if yeni:
        parca += "<b>Aramıza katılanlar</b><br>" + "<br>".join(
            f"{e(y['ad'])} <span class='kucuk'>· {e(y['unvan'])}</span>" for y in yeni) + "<br><br>"
    parca += f"<b>Bugünün menüsü</b><br>{menu[bugun.weekday()]}"
    st.markdown(f"<div class='kutu'><div class='baslik'>BU HAFTA</div><div style='font-size:13px'>{parca}</div></div>",
                unsafe_allow_html=True)

alt_bilgi("Ana Sayfa")
