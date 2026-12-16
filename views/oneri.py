import secrets
from datetime import datetime

import pandas as pd
import streamlit as st

from core import q, yaz, e, kullanici, sayfa_basligi, alt_bilgi, simdi, tarih_tr

TURLER = {
    "Fikir": "Kurum için yeni bir uygulama, ürün ya da çalışma şekli",
    "Öneri": "Var olan bir süreç, hizmet ya da ortamın iyileştirilmesi",
    "Şikâyet": "Yaşadığınız ya da gözlemlediğiniz bir sorun",
    "Teşekkür": "Bir ekibe ya da uygulamaya olumlu geri bildirim",
}
ALANLAR = ["Şirket geneli", "Organizasyon ve süreçler", "Ekip ve yönetim", "Çalışma ortamı",
           "Saha operasyonu", "Müşteri deneyimi", "Bilgi sistemleri", "Yemekhane ve servis",
           "İş sağlığı ve güvenliği", "Eğitim ve gelişim", "Diğer"]
BIRIMLER = ["Bilmiyorum / genel", "Genel Müdürlük", "İnsan Kaynakları", "Bilgi Sistemleri", "Saha Operasyon",
            "Mali İşler", "Satın Alma", "Hukuk", "Kurumsal İletişim", "İdari İşler", "Müşteri Hizmetleri",
            "Teknik İşler", "İş Sağlığı ve Güvenliği"]
GIZLILIK = {
    "Açık": "Adınız ilgili birim ve yöneticilerle paylaşılır.",
    "Anonim": "Adınız kaydedilmez; size verilen takip koduyla durumu izlersiniz.",
    "Gizli (yalnızca İK)": "Adınızı yalnızca İnsan Kaynakları görür. Ekip ve yönetimle ilgili konular için önerilir.",
}
DURUM_RENK = {"Alındı": "", "Değerlendiriliyor": "turuncu", "Kabul edildi": "yesil", "Uygulamaya alındı": "yesil",
              "Uygulandı": "yesil", "Reddedildi": "kirmizi", "Kapatıldı": ""}

sayfa_basligi("Öneri, Fikir ve Şikâyet",
              "Şirketimiz, organizasyonumuz ve ekiplerimiz için fikirlerinizi, önerilerinizi ve şikâyetlerinizi paylaşın",
              "İnsan Kaynakları Müdürlüğü")
k = kullanici()


def rozet(durum):
    return f"<span class='rozet {DURUM_RENK.get(durum, '')}'>{e(durum)}</span>"


# Özet şerit
say = q("SELECT COUNT(*) n, SUM(durum IN ('Kabul edildi','Uygulamaya alındı','Uygulandı')) h FROM oneriler", tek=True)
m = st.columns(4)
m[0].metric("Toplam gönderi", say["n"] or 0)
m[1].metric("Hayata geçen / kabul edilen", say["h"] or 0)
m[2].metric("Panodaki fikir ve öneri", q("SELECT COUNT(*) n FROM oneriler WHERE panoda=1", tek=True)["n"])
yanit = q("SELECT AVG(julianday(guncelleme)-julianday(tarih)) g FROM oneriler WHERE cevap IS NOT NULL AND cevap!=''",
          tek=True)["g"]
m[3].metric("Ortalama yanıt süresi", f"{yanit:.1f} gün" if yanit else "—")

t_yeni, t_pano, t_benim, t_takip = st.tabs(["Yeni gönderi", "Fikir panosu", "Gönderdiklerim", "Takip kodu sorgula"])

# ------------------------------------------------------------------ Yeni gönderi
with t_yeni:
    sol, sag = st.columns([2, 1], gap="large")
    with sol:
        tur = st.segmented_control("Ne paylaşmak istiyorsunuz?", list(TURLER), default="Fikir", key="oneri_tur")
        tur = tur or "Fikir"
        st.caption(TURLER[tur])
        with st.form("oneri_form", clear_on_submit=True):
            c1, c2 = st.columns(2)
            alan = c1.selectbox("Konu alanı", ALANLAR)
            birim = c2.selectbox("İlgili birim", BIRIMLER)
            baslik = st.text_input("Başlık", max_chars=100,
                                   placeholder="Örn. Çıkışta QR kodla ödeme" if tur == "Fikir" else "")
            metin = st.text_area("Açıklama", height=140, max_chars=2000,
                                 placeholder="Ne gözlemlediniz, ne öneriyorsunuz? Nerede, ne zamandan beri?")
            fayda = ""
            if tur in ("Fikir", "Öneri"):
                fayda = st.text_area("Beklenen fayda (isteğe bağlı)", height=70,
                                     placeholder="Zaman, maliyet, müşteri memnuniyeti, çalışan sağlığı…")
            varsayilan = 2 if tur == "Şikâyet" and alan == "Ekip ve yönetim" else (0 if k else 1)
            gizlilik = st.radio("Kimliğim", list(GIZLILIK), index=varsayilan, horizontal=True,
                                help="Anonim gönderimlerde adınız hiçbir yerde saklanmaz.")
            st.caption(GIZLILIK[gizlilik])
            panoda = False
            if tur in ("Fikir", "Öneri"):
                panoda = st.checkbox("Fikir panosunda yayımlansın; çalışma arkadaşlarım destekleyip yorum yapabilsin",
                                     value=True)
            if st.form_submit_button("Gönder", type="primary"):
                if not baslik.strip() or len(metin.strip()) < 15:
                    st.error("Başlık ve en az birkaç cümlelik bir açıklama giriniz.")
                elif gizlilik != "Anonim" and not k:
                    st.error("Açık ya da gizli gönderim için sağ üstten giriş yapınız; anonim olarak da gönderebilirsiniz.")
                else:
                    kod = f"ÖŞ-{secrets.randbelow(9000) + 1000}-{secrets.token_hex(2).upper()}"
                    yaz("INSERT INTO oneriler (tur,alan,birim,baslik,metin,fayda,gizlilik,gonderen,gonderen_birim,"
                        "takip_kodu,panoda,tarih,guncelleme) VALUES (?,?,?,?,?,?,?,?,?,?,?,?,?)",
                        (tur, alan, birim, baslik.strip(), metin.strip(), fayda.strip(), gizlilik,
                         "" if gizlilik == "Anonim" else k["ad"], "" if gizlilik == "Anonim" else k["birim"],
                         kod, int(panoda), simdi(), simdi()))
                    st.success(f"Teşekkürler, gönderiniz alındı. Takip kodunuz: **{kod}**")
                    if gizlilik == "Anonim":
                        st.info("Bu kodu not alın. Anonim gönderiminizin durumunu ve yanıtını yalnızca bu kodla "
                                "'Takip kodu sorgula' sekmesinden görebilirsiniz.")
    with sag:
        st.markdown(
            "<div class='kutu'><div class='baslik'>Süreç nasıl işliyor?</div><div style='font-size:13px;line-height:1.7'>"
            "<b>1. Alındı</b> · Gönderiniz İK'ya ulaşır, 3 iş günü içinde ilgili birime yönlendirilir.<br>"
            "<b>2. Değerlendiriliyor</b> · Sorumlu birim inceler, gerekirse sizinle görüşür.<br>"
            "<b>3. Karar</b> · Kabul edildi, uygulamaya alındı ya da gerekçesiyle reddedildi.<br>"
            "<b>4. Yanıt</b> · Sonuç size ve fikir panosunda herkese duyurulur.</div></div>"
            "<div class='kutu'><div class='baslik'>Gizlilik</div><div style='font-size:13px;line-height:1.7'>"
            "Şikâyetler fikir panosunda <b>yayımlanmaz</b>.<br>Anonim gönderimlerde adınız kaydedilmez.<br>"
            "Kişilere yönelik hakaret ve kişisel veri içeren gönderiler değerlendirmeye alınmaz.</div></div>"
            "<div class='kutu'><div class='baslik'>Acil durumlar</div><div style='font-size:13px;line-height:1.7'>"
            "İş kazası ya da can güvenliğini tehdit eden durumlarda önce 112'yi arayın ve bölge şefinize haber verin. "
            "Bilgisayar ve sistem arızaları için: <b>BT Destek 1500</b>.</div></div>", unsafe_allow_html=True)

# ------------------------------------------------------------------ Fikir panosu
with t_pano:
    c1, c2, c3 = st.columns([1.3, 1.3, 1])
    f_alan = c1.multiselect("Konu alanı", ALANLAR, placeholder="Tüm alanlar")
    f_durum = c2.multiselect("Durum", list(DURUM_RENK), placeholder="Tüm durumlar")
    sirala = c3.selectbox("Sırala", ["En çok desteklenen", "En yeni", "Son yanıtlanan"])
    sql = ("SELECT o.*, (SELECT COUNT(*) FROM oneri_destek d WHERE d.oneri_id=o.id) destek, "
           "(SELECT COUNT(*) FROM oneri_yorum y WHERE y.oneri_id=o.id) yorum FROM oneriler o "
           "WHERE panoda=1 AND tur IN ('Fikir','Öneri')")
    p = []
    if f_alan:
        sql += f" AND alan IN ({','.join('?' * len(f_alan))})"; p += f_alan
    if f_durum:
        sql += f" AND durum IN ({','.join('?' * len(f_durum))})"; p += f_durum
    sql += {"En çok desteklenen": " ORDER BY destek DESC, tarih DESC", "En yeni": " ORDER BY tarih DESC",
            "Son yanıtlanan": " ORDER BY guncelleme DESC"}[sirala]
    liste = q(sql, p)
    if not liste:
        st.caption("Bu kriterlere uygun fikir yok. İlk fikri siz paylaşın!")
    benim_destek = {r["oneri_id"] for r in q("SELECT oneri_id FROM oneri_destek WHERE kullanici=?", (k["ad"],))} if k else set()
    for o in liste:
        with st.container(border=True):
            a, b = st.columns([1, 7], vertical_alignment="top")
            with a:
                st.markdown(f"<div style='text-align:center;border:1px solid #e1e1e1;padding:6px 2px'>"
                            f"<div style='font-size:22px;font-weight:700;color:#004B81'>{o['destek']}</div>"
                            f"<div class='kucuk'>destek</div></div>", unsafe_allow_html=True)
                if k:
                    destekledi = o["id"] in benim_destek
                    if st.button("✓ Destekledin" if destekledi else "Destekle", key=f"des_{o['id']}",
                                 use_container_width=True, type="secondary" if destekledi else "primary"):
                        if destekledi:
                            yaz("DELETE FROM oneri_destek WHERE oneri_id=? AND kullanici=?", (o["id"], k["ad"]))
                        else:
                            yaz("INSERT OR IGNORE INTO oneri_destek VALUES (?,?)", (o["id"], k["ad"]))
                        st.rerun()
            with b:
                kim = "Anonim" if o["gizlilik"] != "Açık" else f"{e(o['gonderen'])} · {e(o['gonderen_birim'])}"
                st.markdown(f"<span class='rozet'>{e(o['tur'])}</span><span class='rozet'>{e(o['alan'])}</span>"
                            f"{rozet(o['durum'])}<br><b style='font-size:15.5px'>{e(o['baslik'])}</b><br>"
                            f"<span style='font-size:13.5px'>{e(o['metin'])}</span>"
                            + (f"<br><span class='kucuk'><b>Beklenen fayda:</b> {e(o['fayda'])}</span>" if o["fayda"] else "")
                            + f"<br><span class='kucuk'>{kim} · {tarih_tr(o['tarih'], False)}</span>",
                            unsafe_allow_html=True)
                if o["cevap"]:
                    st.markdown(f"<div style='background:#EEF4FA;border-left:4px solid #004B81;padding:8px 12px;"
                                f"margin-top:6px;font-size:13.5px'><b>{e(o['sorumlu'] or 'İlgili birim')} yanıtı:</b> "
                                f"{e(o['cevap'])}</div>", unsafe_allow_html=True)
                with st.expander(f"Yorumlar ({o['yorum']})"):
                    for y in q("SELECT * FROM oneri_yorum WHERE oneri_id=? ORDER BY id", (o["id"],)):
                        st.markdown(f"<div class='liste-satir'><b>{e(y['yazan'])}</b> "
                                    f"<span class='kucuk'>{y['tarih']}</span><br>{e(y['metin'])}</div>",
                                    unsafe_allow_html=True)
                    if k:
                        with st.form(f"yorum_{o['id']}", clear_on_submit=True, border=False):
                            ym = st.text_input("Yorumunuz", placeholder="Fikre katkınızı yazın…")
                            if st.form_submit_button("Yorum ekle") and ym.strip():
                                yaz("INSERT INTO oneri_yorum (oneri_id,yazan,metin,tarih) VALUES (?,?,?,?)",
                                    (o["id"], k["ad"], ym.strip(), simdi()))
                                st.rerun()
                    else:
                        st.caption("Yorum yazmak ve desteklemek için giriş yapınız.")

# ------------------------------------------------------------------ Gönderdiklerim
with t_benim:
    if not k:
        st.info("Açık ya da gizli gönderilerinizi görmek için sağ üstten giriş yapınız. "
                "Anonim gönderiler için 'Takip kodu sorgula' sekmesini kullanın.")
    else:
        rows = q("SELECT * FROM oneriler WHERE gonderen=? ORDER BY id DESC", (k["ad"],))
        if not rows:
            st.caption("Henüz gönderiniz yok.")
        for o in rows:
            with st.container(border=True):
                st.markdown(f"<span class='rozet'>{e(o['tur'])}</span>{rozet(o['durum'])}"
                            f"<span class='kucuk'>{e(o['takip_kodu'])} · {tarih_tr(o['tarih'], False)} · "
                            f"{e(o['gizlilik'])}</span><br><b>{e(o['baslik'])}</b>", unsafe_allow_html=True)
                if o["cevap"]:
                    st.markdown(f"<div style='background:#EEF4FA;border-left:4px solid #004B81;padding:8px 12px;"
                                f"font-size:13.5px'><b>{e(o['sorumlu'] or 'İlgili birim')} yanıtı:</b> {e(o['cevap'])}</div>",
                                unsafe_allow_html=True)
                else:
                    st.caption("Henüz yanıt verilmedi.")

# ------------------------------------------------------------------ Takip kodu
with t_takip:
    with st.form("takip", border=False):
        kod = st.text_input("Takip kodu", placeholder="ÖŞ-1234-AB12")
        if st.form_submit_button("Sorgula", type="primary") and kod.strip():
            o = q("SELECT * FROM oneriler WHERE UPPER(takip_kodu)=UPPER(?)", (kod.strip(),), tek=True)
            if not o:
                st.error("Bu koda ait bir gönderi bulunamadı. Kodu kontrol edin.")
            else:
                st.markdown(f"<span class='rozet'>{e(o['tur'])}</span>{rozet(o['durum'])}<br><b>{e(o['baslik'])}</b>"
                            f"<br><span class='kucuk'>Gönderim: {tarih_tr(o['tarih'], False)} · Son güncelleme: "
                            f"{o['guncelleme']}</span>", unsafe_allow_html=True)
                st.markdown(f"**Yanıt:** {o['cevap']}" if o["cevap"] else "_Henüz yanıt verilmedi._")

alt_bilgi("Öneri")
