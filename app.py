import streamlit as st

from core import init_db, css, ust_alan

st.set_page_config(page_title="İSPARK Kurumsal İntranet", page_icon="🅿️", layout="wide",
                   initial_sidebar_state="collapsed")
init_db()
css()

sayfalar = [
    st.Page("views/ana_sayfa.py", title="Ana Sayfa", default=True),
    st.Page("views/arama.py", title="Arama"),
    st.Page("views/haberler.py", title="Haberler ve Duyurular"),
    st.Page("views/etkinlikler.py", title="Etkinlik Takvimi"),
    st.Page("views/rehber.py", title="Personel Rehberi"),
    st.Page("views/organizasyon.py", title="Organizasyon Şeması"),
    st.Page("views/izin.py", title="İzin İşlemleri"),
    st.Page("views/bordro.py", title="Bordro ve Belge Talepleri"),
    st.Page("views/kariyer.py", title="İç İlanlar ve Eğitimler"),
    st.Page("views/uygulama_sayfasi.py", title="Uygulamalar ve Araçlar"),
    st.Page("views/talepler.py", title="Talep Oluştur ve Takip Et"),
    st.Page("views/belgeler.py", title="Politika, Prosedür ve Formlar"),
    st.Page("views/sss.py", title="Sık Sorulan Sorular"),
    st.Page("views/otoparklar.py", title="Otoparklarımız"),
    st.Page("views/paylasimlar.py", title="Paylaşımlar ve Teşekkürler"),
    st.Page("views/anketler.py", title="Anketler"),
    st.Page("views/oneri.py", title="Öneri ve Şikâyet"),
    st.Page("views/yonetim.py", title="İçerik ve Talep Yönetimi"),
]

sayfa = st.navigation(sayfalar, position="hidden")   # menü üstte, ispark.istanbul header düzeninde
ust_alan()
sayfa.run()
