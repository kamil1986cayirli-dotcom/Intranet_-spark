"""Kurumsal uygulama kataloğu. Sistem adresleri netleşince "url" alanlarını güncelleyin;
şimdilik tümü İSPARK ana sitesine yönlenir. Gerçek ortamda SSO (AD FS / Entra ID) ile açılır."""
import streamlit as st

VARSAYILAN_URL = "https://ispark.istanbul"

UYGULAMALAR = [
    # ad, açıklama, grup, anahtar kelimeler
    ("Kurumsal E-posta", "Outlook web erişimi", "Ofis ve İletişim", "mail outlook eposta"),
    ("Teams", "Görüntülü toplantı ve mesajlaşma", "Ofis ve İletişim", "toplantı mesaj"),
    ("Elektronik Belge Yönetimi (EBYS)", "Resmi yazışma, evrak ve onaylar", "Ofis ve İletişim", "evrak yazı imza"),
    ("İK Portalı", "Bordro, izin, özlük ve eğitim kayıtları", "İnsan Kaynakları", "bordro maaş izin özlük"),
    ("Eğitim Platformu", "Zorunlu e-eğitimler ve sertifikalar", "İnsan Kaynakları", "eğitim sertifika lms"),
    ("Canias ERP", "Satın alma, stok, finans", "Finans ve Satın Alma", "erp stok satınalma"),
    ("Logo", "Muhasebe ve finans", "Finans ve Satın Alma", "muhasebe fatura"),
    ("QlikView Raporlar", "Yönetim raporları ve panolar", "Raporlama", "rapor pano dashboard"),
    ("CloudOffix", "Operasyon uygulamaları ve iş akışları", "Operasyon", "operasyon crm"),
    ("Saha Yönetimi", "Otopark saha uygulamaları, vardiya ve kasa", "Operasyon", "saha vardiya kasa"),
    ("HGS Mutabakat", "HGS geçiş ve tahsilat mutabakatı", "Operasyon", "hgs tahsilat"),
    ("PTS Plaka Okuma Paneli", "Plaka okuma sonuçları ve geri bildirim", "Operasyon", "plaka kamera pts"),
    ("Jira", "Yazılım talepleri ve proje takibi", "Bilgi Sistemleri", "proje sprint talep"),
    ("BT Destek Talebi", "Arıza, yetki ve donanım talepleri", "Bilgi Sistemleri", "arıza destek şifre yetki"),
]


def url(ad: str) -> str:
    return VARSAYILAN_URL


def uygulama_karti(ad, aciklama, favori_mi=None, on_fav=None, key=""):
    with st.container(border=True):
        st.markdown(f"**{ad}**  \n<span class='kucuk'>{aciklama}</span>", unsafe_allow_html=True)
        c1, c2 = st.columns([1, 1])
        c1.link_button("Aç", url(ad), use_container_width=True)
        if on_fav is not None:
            etiket = "★ Favoride" if favori_mi else "☆ Favorile"
            if c2.button(etiket, key=f"fav_{key}_{ad}", use_container_width=True):
                on_fav(ad)
