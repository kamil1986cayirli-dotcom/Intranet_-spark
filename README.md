# İSPARK Kurumsal İntranet (test sürümü)

Streamlit ile hazırlanmış, görev odaklı bilgi mimarisine sahip kurumsal intranet prototipi. Görünüm ispark.istanbul ile uyumludur: Montserrat yazı tipi, sitenin renk kodları (#004B81, #005491, #005EA1, #FFDA00, #0974C1), beyaz header ve büyük harf üst menü, hızlı erişim kutuları, sarı destek şeridi ve 4 sütunlu mavi footer. Logo, sitedeki resmi dosyadan adresiyle gösterilir.

## Bilgi mimarisi
| Bölüm | Sayfalar |
|---|---|
| Ana Sayfa | Okuma onayı bekleyen duyurular, duyurular, kurumdan haberler, etkinlikler, anket, favori uygulamalar, bekleyen işlerim, hava durumu, doğum günleri / yeni katılanlar / yemek menüsü |
| Haberler ve Duyurular | Haber ve duyuru listesi (filtre, okuma onayı), Etkinlik takvimi (katılım kaydı) |
| Kişiler ve Birimler | Personel rehberi (kart/liste, uzmanlık araması), Organizasyon şeması |
| İzin, Bordro ve Kariyer | İzin talebi ve yönetici onayı, bordro ve belge talepleri, iç ilanlar / eğitim / mentorluk |
| Uygulamalar | Uygulama kataloğu (favoriler, SSO) |
| Saha ve Otoparklar | 193 İSPARK otoparkı: harita, kapasite, anlık doluluk (İBB Açık Veri) |
| Kurum Hayatı | Paylaşımlar ve teşekkür kartları, anketler, öneri / şikâyet (anonim) |
| Yönetim | Kullanım ve arama analitiği, içerik yayınlama, içerik güncelliği, talep / öneri yanıtlama, geri bildirimler |

Her sayfada: sağ üstte aynı yerde tek arama kutusu (kişi, uygulama, duyuru, fikir), sayfa sonunda mikro geri bildirim ("bilgi güncel değil" bildirimi dahil), içerik sorumlusu ve tarih bilgisi.

## Yayınlama (Streamlit Cloud)
1. share.streamlit.io → **Create app** → `kamil1986cayirli-dotcom/Intranet_-spark`, `main`, `app.py`
2. **Advanced settings → Secrets**: `ADMIN_PASSWORD = "güçlü-bir-şifre"`
3. Deploy

## Notlar
- Veriler SQLite'tadır (`intranet.db`); Streamlit Cloud yeniden başlatıldığında örnek veriye döner. Test sonunda Yönetim ekranından CSV indirin.
- Kişi kayıtları örnektir; canlıda İK sisteminden, giriş SSO'dan gelecektir.
- Logo: `assets/ispark_logo.png` dosyası eklenirse gösterilir, yoksa "İSPARK" yazısı çıkar (ispark.istanbul görselin dış sitelerde gösterilmesine izin vermiyor). Renkler: `core.py` (`MAVI_KOYU`, `MAVI`, `MAVI_FOOTER`, `SARI_SITE`).
- "İSPARK'tan haberler" sekmesi ispark.istanbul ana sayfasındaki haberleri okur; erişilemezse son bilinen listeyi gösterir.
- Uygulama adresleri: `uygulamalar.py` (şimdilik hepsi https://ispark.istanbul).
- Dış kaynaklar: Open-Meteo (hava), TRT Haber ve AA RSS (gündem), İBB Açık Veri İSPARK servisi (doluluk). Erişilemezse sayfa yedek içerikle çalışır.

Yerelde: `pip install -r requirements.txt && streamlit run app.py`

Kurum içi sunucu (Docker): `.streamlit/secrets.toml` dosyasını oluşturun, ardından `docker compose up -d --build`. Veritabanı `intranet-data` biriminde (`/data/intranet.db`) tutulur; yol `INTRANET_DB` ortam değişkeniyle değiştirilebilir.

Ayrıntılı kurulum ve aktarım dokümanı: https://claude.ai/artifact/4ALFHAqU7zBRArpfH5VhrD
