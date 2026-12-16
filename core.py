"""İSPARK İntranet — ortak altyapı: veritabanı, görünüm, kullanıcı, arama, ölçümleme."""
import html
import os
import sqlite3
from datetime import date, datetime
from pathlib import Path

import requests
import streamlit as st

BASE = Path(__file__).parent
DB_PATH = Path(os.environ.get("INTRANET_DB", BASE / "intranet.db"))  # Docker: /data/intranet.db

# Kurumsal renkler (kurumsal kimlik kılavuzundaki HEX kodlarıyla güncelleyin)
LACIVERT = "#0B3C74"
SARI = "#F5B400"
GRI = "#F3F5F8"
CIZGI = "#DDE2EA"

GUNLER = ["Pazartesi", "Salı", "Çarşamba", "Perşembe", "Cuma", "Cumartesi", "Pazar"]
AYLAR = ["Ocak", "Şubat", "Mart", "Nisan", "Mayıs", "Haziran", "Temmuz", "Ağustos",
         "Eylül", "Ekim", "Kasım", "Aralık"]


def simdi() -> str:
    return datetime.now().strftime("%Y-%m-%d %H:%M")


def tarih_tr(d=None, gun_adi=True) -> str:
    if d is None:
        d = date.today()
    elif isinstance(d, str):
        d = datetime.fromisoformat(d[:10]).date()
    s = f"{d.day} {AYLAR[d.month - 1]} {d.year}"
    return f"{s}, {GUNLER[d.weekday()]}" if gun_adi else s


def e(s) -> str:
    return html.escape(str(s if s is not None else ""))


def tr_upper(s) -> str:
    """Türkçe büyük harf: i → İ, ı → I (tarayıcının text-transform'u sayfa dili İngilizce olduğu için I yapıyor)."""
    return str(s or "").replace("i", "İ").replace("ı", "I").upper()


# ---------------------------------------------------------------------------
# Veritabanı
# ---------------------------------------------------------------------------

SEMA = """
CREATE TABLE IF NOT EXISTS icerik (          -- haber ve duyurular
    id INTEGER PRIMARY KEY AUTOINCREMENT, tur TEXT, baslik TEXT, ozet TEXT, metin TEXT,
    kategori TEXT, birim TEXT, sorumlu TEXT, onemli INTEGER DEFAULT 0,
    okuma_onayi INTEGER DEFAULT 0, yayin TEXT, gozden_gecirme TEXT);
CREATE TABLE IF NOT EXISTS okundu (icerik_id INTEGER, kullanici TEXT, tarih TEXT,
    PRIMARY KEY (icerik_id, kullanici));
CREATE TABLE IF NOT EXISTS personel (
    id INTEGER PRIMARY KEY, ad TEXT, unvan TEXT, birim TEXT, yonetici_id INTEGER,
    lokasyon TEXT, dahili TEXT, eposta TEXT, uzmanlik TEXT, ise_giris TEXT, dogum_gun TEXT);
CREATE TABLE IF NOT EXISTS belgeler (
    id INTEGER PRIMARY KEY AUTOINCREMENT, kod TEXT, ad TEXT, tur TEXT, kategori TEXT,
    sahibi TEXT, versiyon TEXT, yururluk TEXT, gozden_gecirme TEXT, ozet TEXT);
CREATE TABLE IF NOT EXISTS etkinlikler (
    id INTEGER PRIMARY KEY AUTOINCREMENT, ad TEXT, tarih TEXT, saat TEXT, yer TEXT,
    tur TEXT, aciklama TEXT, kontenjan INTEGER);
CREATE TABLE IF NOT EXISTS katilim (etkinlik_id INTEGER, kullanici TEXT,
    PRIMARY KEY (etkinlik_id, kullanici));
CREATE TABLE IF NOT EXISTS ilanlar (
    id INTEGER PRIMARY KEY AUTOINCREMENT, tur TEXT, baslik TEXT, birim TEXT, lokasyon TEXT,
    son_basvuru TEXT, aciklama TEXT);
CREATE TABLE IF NOT EXISTS basvurular (ilan_id INTEGER, kullanici TEXT, not_ TEXT, tarih TEXT,
    PRIMARY KEY (ilan_id, kullanici));
CREATE TABLE IF NOT EXISTS sss (id INTEGER PRIMARY KEY AUTOINCREMENT, konu TEXT, soru TEXT,
    cevap TEXT, sorumlu TEXT);
CREATE TABLE IF NOT EXISTS paylasimlar (
    id INTEGER PRIMARY KEY AUTOINCREMENT, tur TEXT DEFAULT 'Paylaşım', yazan TEXT, birim TEXT,
    hedef TEXT, metin TEXT, begeni INTEGER DEFAULT 0, tarih TEXT);
CREATE TABLE IF NOT EXISTS yorumlar (id INTEGER PRIMARY KEY AUTOINCREMENT, paylasim_id INTEGER,
    yazan TEXT, metin TEXT, tarih TEXT);
CREATE TABLE IF NOT EXISTS anketler (id INTEGER PRIMARY KEY AUTOINCREMENT, soru TEXT,
    secenekler TEXT, bitis TEXT, aktif INTEGER DEFAULT 1);
CREATE TABLE IF NOT EXISTS oylar (anket_id INTEGER, kullanici TEXT, secim TEXT,
    PRIMARY KEY (anket_id, kullanici));
CREATE TABLE IF NOT EXISTS talepler (       -- BT / idari / İK belge / öneri-şikâyet
    id INTEGER PRIMARY KEY AUTOINCREMENT, kanal TEXT, tur TEXT, konu TEXT, metin TEXT,
    birim TEXT, oncelik TEXT, gonderen TEXT, anonim INTEGER DEFAULT 0,
    durum TEXT DEFAULT 'Alındı', cevap TEXT, tarih TEXT, guncelleme TEXT);
CREATE TABLE IF NOT EXISTS izinler (id INTEGER PRIMARY KEY AUTOINCREMENT, personel TEXT, tur TEXT,
    baslangic TEXT, bitis TEXT, gun REAL, vekil TEXT, aciklama TEXT,
    durum TEXT DEFAULT 'Onay Bekliyor', tarih TEXT);
CREATE TABLE IF NOT EXISTS oneriler (      -- öneri, fikir, şikâyet, teşekkür
    id INTEGER PRIMARY KEY AUTOINCREMENT, tur TEXT, alan TEXT, birim TEXT, baslik TEXT, metin TEXT,
    fayda TEXT, gizlilik TEXT, gonderen TEXT, gonderen_birim TEXT, takip_kodu TEXT,
    durum TEXT DEFAULT 'Alındı', sorumlu TEXT, cevap TEXT, panoda INTEGER DEFAULT 0,
    tarih TEXT, guncelleme TEXT);
CREATE TABLE IF NOT EXISTS oneri_destek (oneri_id INTEGER, kullanici TEXT, PRIMARY KEY (oneri_id, kullanici));
CREATE TABLE IF NOT EXISTS oneri_yorum (id INTEGER PRIMARY KEY AUTOINCREMENT, oneri_id INTEGER, yazan TEXT,
    metin TEXT, tarih TEXT);
CREATE TABLE IF NOT EXISTS favoriler (kullanici TEXT, uygulama TEXT, PRIMARY KEY (kullanici, uygulama));
CREATE TABLE IF NOT EXISTS olcum (id INTEGER PRIMARY KEY AUTOINCREMENT, tur TEXT, deger TEXT,
    sonuc INTEGER, kullanici TEXT, tarih TEXT);  -- sayfa görüntüleme ve arama kayıtları
CREATE TABLE IF NOT EXISTS geri_bildirim (id INTEGER PRIMARY KEY AUTOINCREMENT, sayfa TEXT,
    tur TEXT, puan INTEGER, metin TEXT, gonderen TEXT, tarih TEXT);
"""


def db():
    con = sqlite3.connect(DB_PATH, check_same_thread=False, timeout=10)
    con.row_factory = sqlite3.Row
    return con


def q(sql, params=(), tek=False):
    con = db()
    try:
        cur = con.execute(sql, params)
        return cur.fetchone() if tek else cur.fetchall()
    finally:
        con.close()


def yaz(sql, params=()):
    con = db()
    try:
        cur = con.execute(sql, params)
        con.commit()
        return cur.lastrowid
    finally:
        con.close()


@st.cache_resource
def init_db():
    con = db()
    con.executescript(SEMA)
    if con.execute("SELECT COUNT(*) FROM icerik").fetchone()[0] == 0:
        from ornek_veri import yukle
        yukle(con)
        con.commit()
    if con.execute("SELECT COUNT(*) FROM oneriler").fetchone()[0] == 0:
        from ornek_veri import yukle_oneriler
        yukle_oneriler(con)
        con.commit()
    con.close()
    return True


# ---------------------------------------------------------------------------
# Kullanıcı
# ---------------------------------------------------------------------------

def kullanici():
    return st.session_state.get("kullanici")


def kad() -> str:
    k = kullanici()
    return k["ad"] if k else "Misafir"


def giris_gerekli(mesaj="Bu işlem için sağ üstteki Giriş menüsünden oturum açınız.") -> bool:
    if kullanici():
        return True
    st.info(mesaj)
    return False


# ---------------------------------------------------------------------------
# Ölçümleme (NN/g: arama başarı oranı, sayfa kullanımı)
# ---------------------------------------------------------------------------

def olc(tur, deger, sonuc=None):
    if tur == "sayfa":
        if st.session_state.get("_son_sayfa") == deger:
            return
        st.session_state["_son_sayfa"] = deger
    try:
        yaz("INSERT INTO olcum (tur,deger,sonuc,kullanici,tarih) VALUES (?,?,?,?,?)",
            (tur, deger, sonuc, kad(), simdi()))
    except Exception:
        pass


# ---------------------------------------------------------------------------
# Görünüm
# ---------------------------------------------------------------------------

LOGO_PATH = BASE / "assets" / "ispark_logo.png"   # kurumsal logo dosyası buraya konur


def logo_html(yukseklik=36):
    """assets/ispark_logo.png varsa onu gömer; yoksa düz yazı gösterir.
    (ispark.istanbul görselin başka sitelerde gösterilmesine izin vermediği için adresten bağlanmıyor.)"""
    if LOGO_PATH.exists():
        import base64
        veri = base64.b64encode(LOGO_PATH.read_bytes()).decode()
        return f'<img src="data:image/png;base64,{veri}" alt="İSPARK" style="height:{yukseklik}px;width:auto;flex:0 0 auto">'
    return (f'<span style="font-size:{round(yukseklik * 0.72)}px;font-weight:700;color:{MAVI_KOYU};letter-spacing:.5px;'
            f'line-height:1;flex:0 0 auto">İSPARK</span>')
MAVI_KOYU = "#004B81"
MAVI = "#005491"
MAVI_FOOTER = "#005EA1"
MAVI_AKTIF = "#0974C1"
SARI_SITE = "#FFDA00"

CSS = f"""
<style>
  @import url('https://fonts.googleapis.com/css2?family=Montserrat:wght@400;500;600;700&display=swap');
  html, body, [class*="st-"], .stMarkdown, button, input, textarea, select {{ font-family: 'Montserrat', sans-serif !important; }}
  .material-symbols-rounded, [data-testid="stIconMaterial"] {{ font-family: 'Material Symbols Rounded' !important; }}
  [data-testid="stSidebar"], [data-testid="stSidebarCollapsedControl"], header[data-testid="stHeader"],
  [data-testid="stToolbar"], [data-testid="stDecoration"] {{ display:none !important; }}
  .block-container {{ padding-top: .4rem; padding-bottom: 0; max-width: 1320px; }}
  h1, h2, h3 {{ color:{MAVI_KOYU}; font-weight:700 !important; }}

  /* Header */
  .st-key-header {{ border-bottom:1px solid #e1e1e1; padding:6px 0 4px 0; margin-bottom:0; }}
  .st-key-menu [data-testid="stPageLink"], .st-key-menu [data-testid="stPopover"] {{ margin:0 !important; }}
  .st-key-menu [data-testid="stPageLink"] a, .st-key-menu [data-testid="stPopover"] button {{
      background:transparent !important; border:none !important; box-shadow:none !important;
      padding:0 9px !important; height:38px; min-height:38px; display:flex; align-items:center; margin:0 !important; }}
  .st-key-menu p {{ margin:0 !important; line-height:1.2 !important; }}
  .st-key-menu [data-testid="stMarkdownContainer"] {{ display:flex; align-items:center; width:auto !important; flex:0 0 auto !important; }}
  .st-key-menu [data-testid="stMarkdownContainer"], .st-key-menu [data-testid="stMarkdownContainer"] p {{ width:auto !important; max-width:none !important; overflow:visible !important; text-overflow:clip !important; }}
  .st-key-menu button * {{ min-width:auto !important; max-width:none !important; overflow:visible !important; }}
  .st-key-menu a > *, .st-key-menu button > div, .st-key-menu button > div > div {{ width:auto !important; flex:0 0 auto !important; }}
  .st-key-logo {{ overflow:visible; flex:0 0 auto !important; }}
  .st-key-menu {{ flex:1 1 auto !important; min-width:0; }}
  @media (max-width:1380px) {{ .logo-yazi {{ display:none; }} .st-key-menu [data-testid="stPageLink"] a, .st-key-menu [data-testid="stPopover"] button {{ padding:0 5px !important; }} .st-key-menu p {{ font-size:11.5px !important; }} }}
  .st-key-logo > div {{ overflow:visible; }}
  .st-key-menu [data-testid="stPopoverButton"] > div > div:last-child {{ display:none !important; }}
  .st-key-menu [data-testid="stPopover"] button {{ padding-right:14px !important; }}
  @media (max-width:1380px) {{ .st-key-menu [data-testid="stPopover"] button {{ padding-right:10px !important; }} }}
  .st-key-menu [data-testid="stPageLink"] p, .st-key-menu [data-testid="stPopover"] button p {{
      font-weight:600 !important; font-size:12px !important; color:#0f0f0f !important; letter-spacing:0; white-space:nowrap; }}
  .st-key-menu [data-testid="stPageLink"] a:hover p, .st-key-menu [data-testid="stPopover"] button:hover p {{ color:{MAVI_AKTIF} !important; }}
  .st-key-menu [data-testid="stPageLink"] a[aria-current="page"] p {{ color:{MAVI_AKTIF} !important; }}
  .st-key-logo [data-testid="stPageLink"] a {{ padding:0 !important; }}
  .st-key-araclar [data-testid="stPopover"] button {{ background:#c7c7c7 !important; border:none !important; height:38px; }}
  .st-key-araclar [data-testid="stPopover"] button p, .st-key-araclar [data-testid="stPopover"] button span {{ color:#fff !important; text-transform:none; font-weight:600; }}
  [data-testid="stPopoverBody"] [data-testid="stPageLink"] p {{ font-size:13.5px; font-weight:500; }}

  /* Mavi karşılama bandı */
  .st-key-karsilama {{ background:{MAVI_KOYU}; padding:16px 22px 18px 22px; margin-top:-2px; height:auto !important; overflow:visible !important; }}
  .st-key-karsilama p {{ margin:0 !important; }}
  .st-key-karsilama [data-testid="stForm"] {{ padding:0; }}
  .st-key-karsilama p, .st-key-karsilama div {{ color:#fff; }}
  .st-key-karsilama input {{ color:#222 !important; background:#fff !important; border-radius:0 !important; }}
  .st-key-karsilama button {{ background:{SARI_SITE} !important; border:none !important; border-radius:0 !important; }}
  .st-key-karsilama button p {{ color:{MAVI_KOYU} !important; font-weight:700; }}

  /* Hızlı erişim kutuları */
  .st-key-kutular {{ gap:0 !important; }}
  .st-key-kutular [data-testid="stColumn"] {{ padding:0 !important; }}
  .st-key-kutular [data-testid="stHorizontalBlock"] {{ gap:0 !important; }}
  .st-key-kutular [data-testid="stPageLink"] a {{ background:{MAVI}; border-radius:0 !important; padding:22px 18px !important;
      min-height:78px; justify-content:flex-start; }}
  .st-key-kutular [data-testid="stColumn"]:nth-child(even) [data-testid="stPageLink"] a {{ background:{MAVI_KOYU}; }}
  .st-key-kutular [data-testid="stColumn"]:last-child [data-testid="stPageLink"] a {{ background:#555; }}
  .st-key-kutular [data-testid="stPageLink"] a:hover {{ filter:brightness(1.12); }}
  .st-key-kutular [data-testid="stPageLink"] p {{ color:#fff !important; font-weight:600; font-size:13px; line-height:1.3; }}
  .st-key-kutular [data-testid="stPageLink"] span[data-testid="stIconMaterial"] {{ color:#fff !important; font-size:34px !important; margin-right:8px; }}

  /* Sekmeler ve kartlar */
  [data-baseweb="tab-list"] {{ gap:4px; }}
  [data-baseweb="tab"] p {{ font-weight:600; font-size:13px; }}
  [data-baseweb="tab"][aria-selected="true"] {{ background:{MAVI_KOYU}; }}
  [data-baseweb="tab"][aria-selected="true"] p {{ color:#fff; }}
  [data-baseweb="tab"] {{ padding:6px 14px !important; }}
  [data-baseweb="tab-highlight"] {{ display:none; }}
  .skart {{ background:#f1f1f1; padding:12px 14px; margin-bottom:10px; min-height:112px; }}
  .skart.onemli {{ border-left:4px solid #C62828; }}
  .skart h4 {{ border-top:3px solid {MAVI_KOYU}; display:inline-block; padding-top:6px; margin:0 0 6px 0;
      font-size:13.5px; font-weight:700; color:#222; line-height:1.35; }}
  .skart .meta {{ font-size:11.5px; color:#666; }}
  .skart a {{ color:#222; text-decoration:none; }}
  .kutu {{ border:1px solid #e1e1e1; padding:10px 12px; margin-bottom:10px; background:#fff; }}
  .kutu .baslik {{ font-weight:700; color:{MAVI_KOYU}; font-size:12.5px; margin-bottom:6px; letter-spacing:.3px; }}
  .stButton button[kind="primary"], .stFormSubmitButton button[kind="primary"] {{ background:{MAVI_KOYU}; border-color:{MAVI_KOYU}; border-radius:0; }}
  .stButton button, .stFormSubmitButton button, .stLinkButton a, .stDownloadButton button {{ border-radius:0; }}
  .sari-buton a {{ background:{SARI_SITE}; color:#222 !important; font-weight:700; font-size:12px; padding:8px 22px; text-decoration:none; display:inline-block; }}

  .bolum {{ font-size:13px; font-weight:700; color:{MAVI_KOYU}; letter-spacing:.4px;
      border-bottom:1px solid #e1e1e1; padding-bottom:5px; margin:12px 0 10px 0; }}
  .kart {{ background:#fff; border:1px solid #e1e1e1; padding:11px 14px; margin-bottom:9px; }}
  .kart h4 {{ margin:0 0 3px 0; font-size:14.5px; color:{MAVI_KOYU}; }}
  .kart .meta {{ font-size:11.5px; color:#6b7585; margin-top:5px; }}
  .kart.onemli {{ border-left:4px solid #B71C1C; }}
  .rozet {{ display:inline-block; font-size:10.5px; padding:1px 6px; background:#f1f1f1; color:#3d4757;
      border:1px solid #d6d6d6; margin-right:5px; vertical-align:middle; }}
  .rozet.kirmizi {{ color:#B71C1C; border-color:#efc4c4; background:#fdf3f3; }}
  .rozet.yesil {{ color:#1B5E20; border-color:#c3e0c5; background:#f2f9f2; }}
  .rozet.turuncu {{ color:#8a5300; border-color:#f0d9a8; background:#fff8ea; }}
  .kucuk {{ font-size:12.5px; color:#5b6575; }}
  .liste-satir {{ padding:6px 0; border-bottom:1px solid #eef1f5; font-size:13.5px; }}
  .liste-satir:last-child {{ border-bottom:none; }}
  div[data-testid="stMetricValue"] {{ color:{MAVI_KOYU}; font-size:26px; font-weight:700; }}
  .test-uyari {{ background:#FFF8E1; border:1px solid #F0D58A; color:#6b5200; font-size:11.5px; padding:4px 10px; margin:8px 0 4px 0; }}

  .bant {{ background:#f1f1f1; color:#222; overflow:hidden; white-space:nowrap; display:flex; align-items:center; margin:0 0 6px 0; }}
  .bant .etiket {{ background:{SARI_SITE}; color:{MAVI_KOYU}; font-weight:700; padding:7px 14px; font-size:12px; flex:0 0 auto; }}
  .bant .kayan {{ display:inline-block; padding-left:100%; animation:kay 110s linear infinite; font-size:12.5px; }}
  .bant .kayan a {{ color:#222; text-decoration:none; margin-right:40px; }}
  .bant .kayan a:hover {{ color:{MAVI_AKTIF}; }}
  .bant:hover .kayan {{ animation-play-state:paused; }}
  @keyframes kay {{ 0% {{ transform:translateX(0); }} 100% {{ transform:translateX(-100%); }} }}
  /* Footer */
  .sari-bant {{ background:{SARI_SITE}; border-radius:40px; display:flex; align-items:center; justify-content:space-between;
      padding:14px 34px; margin:34px 30px -34px 30px; position:relative; z-index:2; color:{MAVI_KOYU}; }}
  .sari-bant .buyuk {{ font-size:22px; font-weight:700; line-height:1.1; }}
  .sari-bant .kucuk2 {{ font-size:11.5px; font-weight:500; }}
  .st-key-footer {{ background:{MAVI_FOOTER}; padding:56px 34px 0 34px; margin:0 -1rem; }}
  .st-key-footer p, .st-key-footer div, .st-key-footer span {{ color:#fff; }}
  .st-key-footer h4 {{ color:#fff; font-size:15px; font-weight:700; margin:0 0 6px 0; }}
  .st-key-footer [data-testid="stPageLink"] a {{ padding:1px 0 !important; min-height:0; background:transparent !important; }}
  .st-key-footer [data-testid="stPageLink"] p {{ color:#fff !important; font-size:12.5px; opacity:.92; }}
  .st-key-footer [data-testid="stPageLink"] a:hover p {{ text-decoration:underline; opacity:1; }}
  .alt-serit {{ background:{MAVI_KOYU}; color:#fff; font-size:11.5px; padding:12px 34px; margin:18px -34px 0 -34px; }}
  .alt-serit a {{ color:#fff; }}
</style>
"""


def css():
    st.markdown(CSS, unsafe_allow_html=True)


def bolum(baslik):
    st.markdown(f'<div class="bolum">{e(tr_upper(baslik))}</div>', unsafe_allow_html=True)


def sayfa_basligi(baslik, aciklama=None, sorumlu=None):
    st.markdown(f'<div style="font-size:12px;color:#777;margin:14px 0 2px 0">Ana Sayfa › {e(baslik)}</div>',
                unsafe_allow_html=True)
    st.markdown(f"## {baslik}")
    alt = []
    if aciklama:
        alt.append(e(aciklama))
    if sorumlu:
        alt.append(f"İçerik sorumlusu: {e(sorumlu)}")
    if alt:
        st.markdown(f'<div class="kucuk" style="margin-top:-8px;margin-bottom:12px">{" · ".join(alt)}</div>',
                    unsafe_allow_html=True)
    olc("sayfa", baslik)


MENU = [
    ("Ana Sayfa", "views/ana_sayfa.py"),
    ("Haberler", [("Haberler ve Duyurular", "views/haberler.py"), ("Etkinlik Takvimi", "views/etkinlikler.py")]),
    ("Kişiler", [("Personel Rehberi", "views/rehber.py"), ("Organizasyon Şeması", "views/organizasyon.py")]),
    ("İK İşlemleri", [("İzin İşlemleri", "views/izin.py"), ("Bordro ve Belge Talepleri", "views/bordro.py"),
                      ("İç İlanlar ve Eğitimler", "views/kariyer.py")]),
    ("Uygulamalar", "views/uygulama_sayfasi.py"),
    ("Öneri ve Şikâyet", "views/oneri.py"),
    ("Otoparklar", "views/otoparklar.py"),
]


def _giris_formu():
    kisiler = q("SELECT id, ad, unvan, birim FROM personel ORDER BY ad")
    etiketler = [f"{p['ad']} · {p['unvan']}" for p in kisiler]
    with st.form("giris", border=False):
        st.caption("Test sürümü: rehberden bir kişi seçin ya da adınızı yazın. "
                   "Canlı ortamda kurumsal hesabınızla (SSO) otomatik açılır.")
        secim = st.selectbox("Rehberden seç", ["—"] + etiketler)
        ad = st.text_input("veya Ad Soyad")
        birim = st.selectbox("Birim", sorted({p["birim"] for p in kisiler}))
        if st.form_submit_button("Giriş yap", type="primary", use_container_width=True):
            if ad.strip():
                st.session_state["kullanici"] = {"ad": ad.strip(), "birim": birim, "id": None, "unvan": None}
                st.rerun()
            elif secim != "—":
                p = kisiler[etiketler.index(secim)]
                st.session_state["kullanici"] = {"ad": p["ad"], "birim": p["birim"], "id": p["id"], "unvan": p["unvan"]}
                st.rerun()


def ust_alan():
    """ispark.istanbul ile aynı düzende header: logo, büyük harf menü, arama ve kullanıcı."""
    with st.container(key="header", horizontal=True, vertical_alignment="center", gap="small", wrap=False):
        with st.container(key="logo", width="content"):
            st.markdown(f'<div style="display:flex;align-items:center;gap:10px">'
                        f'{logo_html(36)}'
                        f'<span style="font-size:10.5px;color:#555;border-left:1px solid #ccc;padding-left:8px;'
                        f'line-height:1.25;white-space:nowrap;flex:0 0 auto" class="logo-yazi">Kurumsal<br>İntranet</span></div>', unsafe_allow_html=True)
        with st.container(key="menu", horizontal=True, vertical_alignment="center", gap=None, wrap=False,
                          horizontal_alignment="center"):
            for ad, hedef in MENU:
                if isinstance(hedef, str):
                    st.page_link(hedef, label=tr_upper(ad), width="content")
                else:
                    with st.popover(tr_upper(ad), type="tertiary"):
                        for alt_ad, alt_hedef in hedef:
                            st.page_link(alt_hedef, label=alt_ad)
        with st.container(key="araclar", horizontal=True, vertical_alignment="center", gap="small", width="content"):
            with st.popover("", icon=":material/search:"):
                with st.form("ust_arama", border=False):
                    terim = st.text_input("Ara", placeholder="Kişi, uygulama, duyuru…")
                    if st.form_submit_button("Ara", type="primary") and terim.strip():
                        st.session_state["arama_terimi"] = terim.strip()
                        st.switch_page("views/arama.py")
            k = kullanici()
            with st.popover(k["ad"].split()[0] if k else "Giriş", icon=":material/person:"):
                if k:
                    st.markdown(f"**{k['ad']}**  \n{k.get('unvan') or k['birim']}")
                    st.page_link("views/yonetim.py", label="İçerik ve talep yönetimi")
                    if st.button("Oturumu kapat", use_container_width=True):
                        for anahtar in ("kullanici", "yonetici"):
                            st.session_state.pop(anahtar, None)
                        st.rerun()
                else:
                    _giris_formu()
    st.markdown('<div class="test-uyari">Test sürümü · Kişi kayıtları ve iş akışları örnek veridir; '
                'gerçek kişisel veri girmeyiniz.</div>', unsafe_allow_html=True)


def alt_bilgi(sayfa):
    """Mikro geri bildirim + ispark.istanbul ile aynı düzende footer."""
    with st.expander("Bu sayfa hakkında geri bildirim"):
        with st.form(f"gb_{sayfa}", clear_on_submit=True, border=False):
            c1, c2 = st.columns([1, 2])
            tur = c1.radio("Bildirim türü", ["Genel görüş", "Bilgi güncel değil", "Hata / çalışmıyor",
                                             "Eksik içerik"], key=f"gbt_{sayfa}")
            puan = c2.select_slider("Sayfayı ne kadar faydalı buldunuz?", [1, 2, 3, 4, 5], value=4,
                                    key=f"gbp_{sayfa}")
            metin = c2.text_area("Açıklama", key=f"gbm_{sayfa}", height=80)
            if st.form_submit_button("Gönder"):
                yaz("INSERT INTO geri_bildirim (sayfa,tur,puan,metin,gonderen,tarih) VALUES (?,?,?,?,?,?)",
                    (sayfa, tur, puan, metin, kad(), simdi()))
                st.success("Teşekkürler, içerik ekibine iletildi.")

    st.markdown(
        '<div class="sari-bant"><div style="display:flex;align-items:center;gap:14px">'
        '<span style="font-size:30px">☏</span><div><div class="buyuk">BT DESTEK 1500</div>'
        '<div class="kucuk2">ARIZA VE YETKİ TALEPLERİ İÇİN DAHİLİ 1500</div></div></div>'
        '<div class="kucuk2" style="text-align:right">Vatandaş başvuruları: <b>ALO 153</b> (1 ve 6)<br>'
        'Fikir, öneri ve şikâyetlerinizi intranetten anonim de iletebilirsiniz</div></div>', unsafe_allow_html=True)
    with st.container(key="footer"):
        sutunlar = st.columns([1, 1, 1, 1, 0.9])
        gruplar = [
            ("KURUMSAL", [("Haberler ve Duyurular", "views/haberler.py"), ("Etkinlik Takvimi", "views/etkinlikler.py"),
                          ("Personel Rehberi", "views/rehber.py"), ("Organizasyon Şeması", "views/organizasyon.py")]),
            ("İK İŞLEMLERİ", [("İzin İşlemleri", "views/izin.py"), ("Bordro ve Belgeler", "views/bordro.py"),
                              ("İç İlanlar ve Eğitimler", "views/kariyer.py")]),
            ("DESTEK", [("Öneri, Fikir ve Şikâyet", "views/oneri.py"), ("Uygulamalar ve BT Destek", "views/uygulama_sayfasi.py"),
                        ]),
            ("KURUM HAYATI", [("Paylaşımlar ve Teşekkürler", "views/paylasimlar.py"), ("Anketler", "views/anketler.py"),
                              ("Otoparklarımız", "views/otoparklar.py")]),
        ]
        for col, (baslik, linkler) in zip(sutunlar, gruplar):
            with col:
                st.markdown(f"<h4>{baslik}</h4>", unsafe_allow_html=True)
                for ad, hedef in linkler:
                    st.page_link(hedef, label=ad)
        with sutunlar[4]:
            st.markdown(f'<div style="background:#fff;padding:8px 10px;display:inline-block;margin-bottom:10px">'
                        f'{logo_html(34)}</div>'
                        '<div style="font-size:11.5px;line-height:1.6">Genel Müdürlük<br>Yamanevler Mah. Alemdağ Cad.<br>'
                        'Karacabey Sok. No:4 Ümraniye / İstanbul<br>Faks: 0216 635 00 83<br>KEP: ispark@hs03.kep.tr</div>',
                        unsafe_allow_html=True)
        st.markdown('<div class="alt-serit"><a href="https://ispark.istanbul/kisisel-verilerin-korunmasi/" target="_blank">'
                    'Kişisel Verilerin Korunması</a> &nbsp;|&nbsp; İSPARK İstanbul Otopark İşletmeleri Tic. A.Ş. · '
                    'Kurumsal İntranet yalnızca kurum içi kullanım içindir · '
                    '<a href="https://ispark.istanbul" target="_blank">ispark.istanbul</a></div>', unsafe_allow_html=True)


# ---------------------------------------------------------------------------
# Dış veri: hava durumu, gündem, otopark doluluk
# ---------------------------------------------------------------------------

WMO = {0: "Açık", 1: "Az bulutlu", 2: "Parçalı bulutlu", 3: "Kapalı", 45: "Sisli", 48: "Sisli",
       51: "Hafif çisenti", 53: "Çisenti", 55: "Yoğun çisenti", 61: "Hafif yağmur", 63: "Yağmurlu",
       65: "Kuvvetli yağmur", 66: "Dondurucu yağmur", 67: "Dondurucu yağmur", 71: "Hafif kar",
       73: "Karlı", 75: "Yoğun kar", 77: "Kar taneli", 80: "Sağanak", 81: "Kuvvetli sağanak",
       82: "Şiddetli sağanak", 85: "Kar sağanağı", 86: "Kar sağanağı", 95: "Gök gürültülü",
       96: "Dolu", 99: "Dolu"}


@st.cache_data(ttl=1800, show_spinner=False)
def hava_durumu():
    try:
        r = requests.get(
            "https://api.open-meteo.com/v1/forecast",
            params={"latitude": 41.01, "longitude": 28.98, "timezone": "Europe/Istanbul",
                    "current": "temperature_2m,weather_code,wind_speed_10m,relative_humidity_2m",
                    "daily": "weather_code,temperature_2m_max,temperature_2m_min,precipitation_probability_max",
                    "forecast_days": 4}, timeout=6)
        r.raise_for_status()
        return r.json()
    except Exception:
        return None


RSS = ["https://www.trthaber.com/manset_articles.rss",
       "https://www.aa.com.tr/tr/rss/default?cat=guncel"]
ORNEK_GUNDEM = [("Gündem akışına şu an ulaşılamıyor", "#")]


@st.cache_data(ttl=900, show_spinner=False)
def gundem(adet=14):
    try:
        import feedparser
    except ImportError:
        return ORNEK_GUNDEM
    sonuc = []
    for url in RSS:
        try:
            r = requests.get(url, timeout=6, headers={"User-Agent": "Mozilla/5.0"})
            for x in feedparser.parse(r.content).entries[: adet // len(RSS) + 1]:
                if x.get("title"):
                    sonuc.append((x["title"].strip(), x.get("link", "#")))
        except Exception:
            continue
    return sonuc[:adet] or ORNEK_GUNDEM


def haber_bandi():
    ic = [r["baslik"] for r in q("SELECT baslik FROM icerik WHERE onemli=1 ORDER BY id DESC LIMIT 2")]
    linkler = "".join(f'<a href="#">■ İSPARK: {e(t)}</a>' for t in ic)
    linkler += "".join(f'<a href="{e(l)}" target="_blank">• {e(t)}</a>' for t, l in gundem())
    st.markdown(f'<div class="bant"><div class="etiket">GÜNDEM</div><div style="overflow:hidden;flex:1">'
                f'<div class="kayan">{linkler}</div></div></div>', unsafe_allow_html=True)


ORNEK_ISPARK_HABER = [
    ("İSPARK Bisiklet Okulu'nda kadınların bisiklet hayali gerçek oldu",
     "https://ispark.istanbul/haberler/ispark-bisiklet-okulunda-kadinlarin-bisiklet-hayali-gercek-oldu/", "Aralık 8, 2026"),
    ("Kartal Komşuluk ve Dayanışma Meydanı zemin altı otoparkı hizmete açıldı",
     "https://ispark.istanbul/haberler/kartal-komsuluk-ve-dayanisma-meydani-zemin-alti-otoparki-hizmete-acildi/", "Kasım 9, 2026"),
    ("4 yeni İSPARK zemin altı otopark hizmete açıldı",
     "https://ispark.istanbul/haberler/4-yeni-ispark-zemin-alti-otopark-hizmete-acildi/", "Kasım 2, 2026"),
    ("İSPARK Bisiklet Okulu eğitimlerine kışın da devam ediyor",
     "https://ispark.istanbul/haberler/ispark-bisiklet-okulu-egitimlerine-kisin-da-devam-ediyor/", "Ekim 19, 2026"),
    ("İSPARK Bisiklet Okulu'na üst üste birincilik ödülü",
     "https://ispark.istanbul/haberler/ispark-bisiklet-okuluna-ust-uste-birincilik-odulu/", "Ekim 16, 2026"),
    ("Halet Çambel Spor Kompleksi ve İSPARK zemin altı otoparkı Üsküdar'da hizmete açıldı",
     "https://ispark.istanbul/haberler/halet-cambel-spor-kompleksi-ve-ispark-zemin-alti-otoparki-uskudarda-hizmete-acildi/", "Ekim 8, 2026"),
]


@st.cache_data(ttl=3600, show_spinner=False)
def ispark_haberleri(adet=6):
    """ispark.istanbul ana sayfasındaki güncel haberler (kamuya açık); erişilemezse son bilinen liste."""
    import re
    try:
        r = requests.get("https://ispark.istanbul/", timeout=8, headers={"User-Agent": "Mozilla/5.0"})
        r.raise_for_status()
        bulunan, gorulen = [], set()
        for link, baslik in re.findall(r'<a[^>]+href="(https://ispark\.istanbul/haberler/[^"]+)"[^>]*>\s*([^<]{8,200}?)\s*</a>', r.text):
            baslik = html.unescape(baslik).strip()
            if link not in gorulen and baslik:
                gorulen.add(link)
                bulunan.append((baslik[:1] + baslik[1:].lower() if baslik.isupper() else baslik, link, ""))
        if len(bulunan) >= 3:
            tarihler = {l: t for _, l, t in ORNEK_ISPARK_HABER}
            return [(b, l, tarihler.get(l, "")) for b, l, _ in bulunan[:adet]]
    except Exception:
        pass
    return ORNEK_ISPARK_HABER[:adet]


@st.cache_data(ttl=300, show_spinner=False)
def otopark_verisi():
    """İBB Açık Veri İSPARK servisi; erişilemezse yerel liste (doluluk bilgisi olmadan)."""
    import json
    try:
        r = requests.get("https://api.ibb.gov.tr/ispark/Park", timeout=8)
        r.raise_for_status()
        veri = r.json()
        if isinstance(veri, list) and veri:
            return veri, True
    except Exception:
        pass
    return json.loads((BASE / "data" / "otoparklar.json").read_text(encoding="utf-8")), False
