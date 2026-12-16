"""Test sürümü için örnek veriler. Kişi adları (Bilgi Sistemleri Müdürü hariç) kurgusaldır."""
import json
from datetime import date, datetime, timedelta

BUGUN = date.today()


def g(gun):
    return (BUGUN + timedelta(days=gun)).isoformat()


GUNLER = ["Pazartesi", "Salı", "Çarşamba", "Perşembe", "Cuma", "Cumartesi", "Pazar"]
AYLAR = ["Ocak", "Şubat", "Mart", "Nisan", "Mayıs", "Haziran", "Temmuz", "Ağustos", "Eylül", "Ekim", "Kasım", "Aralık"]


def yazi(d):
    return f"{d.day} {AYLAR[d.month - 1]} {GUNLER[d.weekday()]}"


YILSONU = date(BUGUN.year, 12, 31)


def z(gun, saat="09:30"):
    return f"{g(gun)} {saat}"


PERSONEL = [
    # id, ad, unvan, birim, yonetici_id, lokasyon, dahili, uzmanlık
    (1, "Ahmet Karaca", "Genel Müdür", "Genel Müdürlük", None, "GM Yamanevler", "1000", "Strateji, yönetim"),
    (2, "Nihat Er", "Genel Müdür Yardımcısı (İşletmeler)", "İşletmeler GMY", 1, "GM Yamanevler", "1010", "Otopark işletmeciliği"),
    (3, "Sevgi Tunç", "Genel Müdür Yardımcısı (Mali ve İdari İşler)", "Mali ve İdari İşler GMY", 1, "GM Yamanevler", "1020", "Finans, bütçe"),
    (4, "Kamil Çayırlı", "Bilgi Sistemleri Müdürü", "Bilgi Sistemleri", 2, "GM Yamanevler", "1501", "Dijital dönüşüm, yapay zekâ, kurumsal mimari"),
    (5, "Selin Aydın", "Bilgi Sistemleri Şefi", "Bilgi Sistemleri", 4, "GM Yamanevler", "1502", ".NET, entegrasyon"),
    (6, "Onur Polat", "Yazılım Uzmanı", "Bilgi Sistemleri", 5, "GM Yamanevler", "1503", ".NET, API"),
    (7, "Gizem Arı", "Yazılım Uzmanı", "Bilgi Sistemleri", 5, "GM Yamanevler", "1504", "Mobil, raporlama"),
    (8, "Cem Uğur", "Altyapı ve Operasyon Şefi", "Bilgi Sistemleri", 4, "GM Yamanevler", "1510", "Ağ, sunucu, güvenlik"),
    (9, "Barış Ekin", "Sistem Uzmanı", "Bilgi Sistemleri", 8, "GM Yamanevler", "1511", "Sanallaştırma, yedekleme"),
    (10, "Ayşe Demir", "İnsan Kaynakları Müdürü", "İnsan Kaynakları", 3, "GM Yamanevler", "1200", "Bordro, özlük"),
    (11, "Merve Ateş", "İK Uzmanı", "İnsan Kaynakları", 10, "GM Yamanevler", "1204", "İşe alım, eğitim"),
    (12, "Elif Yıldız", "Muhasebe Müdürü", "Mali İşler", 3, "GM Yamanevler", "1100", "Muhasebe, vergi"),
    (13, "Tolga Sezer", "Muhasebe Uzmanı", "Mali İşler", 12, "GM Yamanevler", "1108", "Tahsilat, HGS mutabakat"),
    (14, "Burak Şahin", "Satın Alma Müdürü", "Satın Alma", 3, "GM Yamanevler", "1400", "İhale, sözleşme"),
    (15, "Deniz Öztürk", "Hukuk Müşaviri", "Hukuk", 1, "GM Yamanevler", "1300", "Sözleşmeler, KVKK"),
    (16, "Murat Kaya", "Saha Operasyon Müdürü", "Saha Operasyon", 2, "GM Yamanevler", "2300", "Otopark operasyonu"),
    (17, "Hakan Arslan", "Bölge Şefi (Avrupa)", "Saha Operasyon", 16, "Yenikapı", "2316", "Kapalı otoparklar"),
    (18, "Serkan Bulut", "Bölge Şefi (Anadolu)", "Saha Operasyon", 16, "Kadıköy", "2320", "Yol üstü park"),
    (19, "Fatma Kılıç", "Otopark Sorumlusu", "Saha Operasyon", 17, "Yenikapı", "2331", "Vardiya yönetimi"),
    (20, "Emre Doğan", "Otopark Sorumlusu", "Saha Operasyon", 18, "Kadıköy", "2341", "Abonelik işlemleri"),
    (21, "Zeynep Koç", "Müşteri Hizmetleri Uzmanı", "Müşteri Hizmetleri", 22, "GM Yamanevler", "1901", "Çağrı merkezi, CİMER"),
    (22, "Okan Yalın", "Müşteri Hizmetleri Müdürü", "Müşteri Hizmetleri", 2, "GM Yamanevler", "1900", "Müşteri deneyimi"),
    (23, "Pınar Esen", "Kurumsal İletişim Müdürü", "Kurumsal İletişim", 1, "GM Yamanevler", "1600", "İç iletişim, basın"),
    (24, "Kerem Aksu", "İdari İşler Şefi", "İdari İşler", 3, "GM Yamanevler", "1700", "Bina, araç, yemekhane"),
    (25, "Nazlı Tan", "İSG Uzmanı", "İş Sağlığı ve Güvenliği", 3, "GM Yamanevler", "1750", "Saha denetimi, eğitim"),
    (26, "Hüseyin Akın", "Teknik Bakım Şefi", "Teknik İşler", 2, "GM Yamanevler", "2500", "Bariyer, kamera, PTS"),
    (27, "Yusuf Er", "Teknik Personel", "Teknik İşler", 26, "Saha", "2510", "Elektrik, bariyer"),
]

DOGUM = {11: 0, 13: 2, 19: 4, 7: 6}       # personel_id: bugünden kaç gün sonra
GIRIS = {21: -6, 9: -12}                   # yeni katılanlar


def yukle(con):
    for p in PERSONEL:
        pid, ad, unvan, birim, yon, lok, dah, uzm = p
        eposta = (ad.lower().replace(" ", ".").replace("ç", "c").replace("ş", "s").replace("ğ", "g")
                  .replace("ı", "i").replace("ö", "o").replace("ü", "u")) + "@ispark.istanbul"
        giris = date(2026, 11, 9).isoformat() if pid == 4 else g(GIRIS.get(pid, -500 - pid * 260))
        dg = g(DOGUM[pid]) if pid in DOGUM else g(40 + pid * 11)
        con.execute("INSERT INTO personel VALUES (?,?,?,?,?,?,?,?,?,?,?)",
                    (pid, ad, unvan, birim, yon, lok, dah, eposta, uzm, giris, dg[5:]))

    icerik = [
        ("Duyuru", "Yılsonu demirbaş sayımı 22-26 Aralık'ta yapılacak",
         "Tüm otopark ve birimlerde sayım listeleri Satın Alma Müdürlüğü'nden teslim alınmalıdır.",
         "Yılsonu demirbaş sayımı 22-26 Aralık tarihleri arasında yapılacaktır.\n\n"
         "- Birim sorumluları sayım listelerini 19 Aralık'a kadar Satın Alma Müdürlüğü'nden teslim alır.\n"
         "- Sayım sonuçları 29 Aralık'a kadar sisteme girilir.\n- Sorular için: Dahili 1400",
         "Genel", "Satın Alma", "Burak Şahin", 1, 1, z(-1), g(14)),
        ("Duyuru", "Bilgi güvenliği farkındalık eğitimi zorunludur",
         "Tüm çalışanların e-eğitimi 31 Ocak'a kadar tamamlaması gerekiyor.",
         "KVKK ve bilgi güvenliği politikası kapsamında yıllık farkındalık eğitimi zorunludur.\n\n"
         "- Süre: yaklaşık 40 dakika\n- Erişim: İK İşlemleri > İç İlanlar ve Eğitimler\n"
         "- Son tarih: 31 Ocak", "Bilgi Sistemleri", "Bilgi Sistemleri", "Kamil Çayırlı", 1, 1, z(-2), g(45)),
        ("Duyuru", "31 Aralık personel servis saatleri",
         f"{yazi(YILSONU)} günü servisler 16:00'da hareket edecek, 1 Ocak resmi tatildir.",
         f"{yazi(YILSONU)} günü personel servisleri 16:00'da hareket edecektir. "
         "1 Ocak resmi tatil olup saha vardiyaları bölge şeflerinin planına göre devam edecektir.",
         "İdari İşler", "İdari İşler", "Kerem Aksu", 0, 0, z(-1, "14:10"), g(20)),
        ("Duyuru", "Kan bağışı kampanyası",
         f"Kızılay aracı {yazi(BUGUN + timedelta(days=4))} günü Genel Müdürlük otoparkında olacak.",
         f"Kızılay ile birlikte {yazi(BUGUN + timedelta(days=4))} günü 10:00-16:00 arasında Genel Müdürlük otoparkında "
         "kan bağışı aracı bulunacaktır.", "Sosyal", "Kurumsal İletişim", "Pınar Esen", 0, 0, z(-3), g(10)),
        ("Haber", "Genel Müdürümüzden yılsonu mesajı",
         f"{BUGUN.year} yılında sahada ve merkezde hizmetimize katkı veren tüm çalışma arkadaşlarımıza teşekkürler.",
         "Değerli çalışma arkadaşlarım,\n\nGeride bıraktığımız yıl, sahada ve merkezde gösterdiğiniz özveri "
         "sayesinde İstanbullulara kesintisiz hizmet verdik. Önümüzdeki dönemde otopark giriş-çıkışlarında "
         "teknolojiyi daha fazla kullanacak, müşterilerimizin bekleme sürelerini kısaltacağız.\n\n"
         "Hepinize sağlıklı ve huzurlu bir yıl dilerim.", "Yönetimden", "Genel Müdürlük", "Kurumsal İletişim",
         0, 0, z(-1, "11:00"), g(30)),
        ("Haber", "Plaka okuma doğruluğunu artırma çalışması başladı",
         "Bilgi Sistemleri, PTS kameralarının okuyamadığı plakalar için yeni bir okuma modelini test ediyor.",
         "Giriş-çıkışlarda kameraların okuyamadığı araçların oranını düşürmek için Bilgi Sistemleri "
         "Müdürlüğü'nün geliştirdiği okuma modeli pilot otoparklarda deneniyor. Saha ekiplerinden gelen "
         "geri bildirimler modelin eğitiminde kullanılıyor.", "Projeler", "Bilgi Sistemleri", "Kamil Çayırlı",
         0, 0, z(-4), g(60)),
        ("Haber", "Yenikapı ekibine teşekkür",
         "Hafta sonu etkinlik yoğunluğunda Yenikapı otoparkında giriş-çıkışlar sorunsuz yönetildi.",
         "Cumartesi günü Yenikapı'daki etkinlik nedeniyle gün içinde kapasitenin üzerinde talep oluştu. "
         "Bölge ekibimiz ek vardiya düzeniyle giriş-çıkışları aksatmadan yönetti.", "Saha", "Saha Operasyon",
         "Murat Kaya", 0, 0, z(-5), g(30)),
    ]
    for r in icerik:
        con.execute("INSERT INTO icerik (tur,baslik,ozet,metin,kategori,birim,sorumlu,onemli,okuma_onayi,"
                    "yayin,gozden_gecirme) VALUES (?,?,?,?,?,?,?,?,?,?,?)", r)

    belgeler = [
        ("İK-PR-01", "İzin Prosedürü", "Prosedür", "İnsan Kaynakları", "Ayşe Demir", "3.1", g(-200), g(165),
         "Yıllık, mazeret, ücretsiz ve yasal izinlerin talep, onay ve kayıt süreçleri."),
        ("İK-PR-04", "Fazla Mesai ve Vardiya Prosedürü", "Prosedür", "İnsan Kaynakları", "Ayşe Demir", "2.0",
         g(-410), g(-45), "Saha vardiya planlaması, fazla mesai onayı ve puantaj kuralları."),
        ("İK-FR-02", "İzin Talep Formu (kâğıt)", "Form", "İnsan Kaynakları", "Merve Ateş", "1.2", g(-300), g(65),
         "Sistem erişimi olmayan saha personeli için kâğıt izin formu."),
        ("BS-PL-01", "Bilgi Güvenliği Politikası", "Politika", "Bilgi Sistemleri", "Kamil Çayırlı", "4.0",
         g(-120), g(245), "Bilgi varlıklarının korunması, erişim yetkileri, şifre ve cihaz kullanım kuralları."),
        ("BS-PR-03", "Yapay Zekâ Kullanım ve Yönetişim Prosedürü", "Prosedür", "Bilgi Sistemleri",
         "Kamil Çayırlı", "1.0", g(-10), g(355),
         "Kurum içinde yapay zekâ araçlarının onaylı kullanımı, veri sınıflandırması ve sorumluluklar."),
        ("BS-PR-05", "Yetki Talep ve Kullanıcı Yönetimi Prosedürü", "Prosedür", "Bilgi Sistemleri",
         "Selin Aydın", "2.2", g(-500), g(-130), "Uygulama yetki talebi, onay akışı ve yetki gözden geçirme."),
        ("HK-PL-01", "KVKK Aydınlatma ve Kişisel Veri Politikası", "Politika", "Hukuk", "Deniz Öztürk", "3.0",
         g(-90), g(275), "Kişisel verilerin işlenmesi, saklanması ve imhası; plaka verisi dahil."),
        ("İSG-PR-02", "Saha İş Sağlığı ve Güvenliği Talimatı", "Talimat", "İş Sağlığı ve Güvenliği",
         "Nazlı Tan", "5.1", g(-60), g(305), "Otopark sahasında KKD, trafik, yangın ve acil durum kuralları."),
        ("İSG-FR-01", "Ramak Kala Bildirim Formu", "Form", "İş Sağlığı ve Güvenliği", "Nazlı Tan", "1.0",
         g(-150), g(215), "Kaza ile sonuçlanmayan tehlikeli durumların bildirimi."),
        ("Mİ-PR-02", "Harcırah ve Masraf Prosedürü", "Prosedür", "Mali İşler", "Elif Yıldız", "2.0",
         g(-240), g(125), "Görev yolculuğu, masraf beyanı ve avans kapatma kuralları."),
        ("SA-PR-01", "Satın Alma Prosedürü", "Prosedür", "Satın Alma", "Burak Şahin", "6.0", g(-330), g(35),
         "Talep, teklif, onay limitleri ve sözleşme süreçleri."),
        ("Kİ-KL-01", "Kurumsal Kimlik Kılavuzu", "Kılavuz", "Kurumsal İletişim", "Pınar Esen", "2.0",
         g(-700), g(-335), "Logo, renk, yazı tipi ve şablon kullanım kuralları."),
    ]
    for b in belgeler:
        con.execute("INSERT INTO belgeler (kod,ad,tur,kategori,sahibi,versiyon,yururluk,gozden_gecirme,ozet) "
                    "VALUES (?,?,?,?,?,?,?,?,?)", b)

    etkinlikler = [
        ("Kan bağışı", g(4), "10:00-16:00", "Genel Müdürlük otoparkı", "Sosyal",
         "Kızılay iş birliğiyle kan bağışı.", 80),
        ("Yeni yıl buluşması", g(11), "17:30", "Genel Müdürlük yemekhane", "Sosyal",
         "Yılsonu kutlaması; saha ekiplerine ayrıca bölge buluşması yapılacaktır.", 150),
        ("Yapay zekâ araçları bilgilendirme oturumu", g(8), "14:00", "Toplantı Salonu 2 / Teams", "Eğitim",
         "Onaylı yapay zekâ araçları ve yeni kullanım prosedürü hakkında 45 dakikalık oturum.", 60),
        ("Yangın tatbikatı (GM binası)", g(16), "11:00", "Genel Müdürlük", "İSG",
         "Tüm GM çalışanlarının katılımı zorunludur.", None),
        ("Bölge şefleri aylık toplantısı", g(2), "09:30", "Toplantı Salonu 1", "Toplantı",
         "Aralık ayı saha performansı ve kış dönemi tedbirleri.", 20),
    ]
    for r in etkinlikler:
        con.execute("INSERT INTO etkinlikler (ad,tarih,saat,yer,tur,aciklama,kontenjan) VALUES (?,?,?,?,?,?,?)", r)

    ilanlar = [
        ("İç İlan", "Otopark Sorumlusu", "Saha Operasyon", "Anadolu Yakası", g(12),
         "En az 2 yıl saha deneyimi, vardiya yönetimi ve müşteri iletişiminde başarılı."),
        ("İç İlan", "Raporlama Uzmanı (QlikView)", "Bilgi Sistemleri", "Genel Müdürlük", g(20),
         "SQL ve QlikView bilgisi; operasyon verilerinden yönetim raporu hazırlama deneyimi."),
        ("Eğitim", "Bilgi güvenliği farkındalık e-eğitimi (zorunlu)", "Bilgi Sistemleri", "Çevrimiçi", g(48),
         "Yaklaşık 40 dakika; tamamlayanlara sertifika verilir."),
        ("Eğitim", "Zor müşteriyle iletişim", "İnsan Kaynakları", "GM Eğitim Salonu", g(9),
         "Saha ve çağrı merkezi çalışanları için yarım günlük sınıf eğitimi."),
        ("Mentorluk", "Yeni şeflere mentorluk programı", "İnsan Kaynakları", "Hibrit", g(25),
         "6 ay sürecek, aylık birebir görüşmelerle yürütülen program."),
    ]
    for r in ilanlar:
        con.execute("INSERT INTO ilanlar (tur,baslik,birim,lokasyon,son_basvuru,aciklama) VALUES (?,?,?,?,?,?)", r)

    sss = [
        ("İzin", "Yıllık izin hakkım ne kadar?", "Kıdeminize göre belirlenir: 1-5 yıl arası 14 gün, 5-15 yıl arası 20 gün, 15 yıl ve üzeri 26 gün. Kalan hakkınızı "
         "İzin İşlemleri sayfasında görebilirsiniz.", "İnsan Kaynakları"),
        ("Bordro", "Bordroma nereden ulaşırım?", "İK İşlemleri > Bordro ve Belge Talepleri sayfasından son 6 ayın bordrosunu "
         "görüntüleyebilirsiniz.", "İnsan Kaynakları"),
        ("BT", "Şifremi unuttum, ne yapmalıyım?", "Uygulamalar > BT Destek Talebi üzerinden şifre sıfırlama "
         "seçeneğiyle talep açın ya da BT Destek Dahili 1500'ü arayın.", "Bilgi Sistemleri"),
        ("BT", "ChatGPT gibi yapay zekâ araçlarını kullanabilir miyim?", "Yalnızca onaylı araçlar ve kişisel/"
         "kurumsal veri içermeyen içeriklerle kullanılabilir. Ayrıntılar BS-PR-03 prosedüründedir.",
         "Bilgi Sistemleri"),
        ("Belge", "Çalışma belgesi nasıl alırım?", "İK İşlemleri > Bordro ve Belge Talepleri sayfasından talep oluşturun; "
         "belge 2 iş günü içinde e-postanıza gönderilir.", "İnsan Kaynakları"),
        ("Saha", "Kaza veya ramak kala olayı nasıl bildirilir?", "Önce sahayı güvene alın, bölge şefinize haber "
         "verin; ardından İSG-FR-01 formunu doldurun ve İSG uzmanına iletin.",
         "İş Sağlığı ve Güvenliği"),
        ("Masraf", "Görev yolculuğu masrafımı nasıl beyan ederim?", "Mİ-PR-02 prosedürüne göre fişlerle birlikte "
         "Mali İşler'e 15 gün içinde iletilir.", "Mali İşler"),
    ]
    for r in sss:
        con.execute("INSERT INTO sss (konu,soru,cevap,sorumlu) VALUES (?,?,?,?)", r)

    paylasimlar = [
        ("Teşekkür", "Murat Kaya", "Saha Operasyon", "Hakan Arslan",
         "Hafta sonu Yenikapı'daki yoğunlukta ekibini çok iyi yönetti. Eline sağlık!", 12, z(-2)),
        ("Paylaşım", "Merve Ateş", "İnsan Kaynakları", None,
         "Ekim-Kasım iç eğitim programına katılan herkese teşekkürler. Sertifikalar bu hafta birimlere dağıtılıyor.",
         7, z(-3)),
        ("Paylaşım", "Selin Aydın", "Bilgi Sistemleri", None,
         "Yeni intranetin test sürümü yayında. Sayfaların altındaki geri bildirim alanından görüşlerinizi bekliyoruz.",
         9, z(0, "08:45")),
    ]
    for r in paylasimlar:
        con.execute("INSERT INTO paylasimlar (tur,yazan,birim,hedef,metin,begeni,tarih) VALUES (?,?,?,?,?,?,?)", r)

    con.execute("INSERT INTO anketler (soru,secenekler,bitis) VALUES (?,?,?)",
                ("Yeni yıl buluşması için hangi gün size daha uygun?",
                 json.dumps(["Perşembe akşamı", "Cuma akşamı", "Cumartesi öğlen"], ensure_ascii=False), g(5)))
    con.execute("INSERT INTO anketler (soru,secenekler,bitis) VALUES (?,?,?)",
                ("Yemekhane hizmetinden memnuniyetiniz?",
                 json.dumps(["Çok memnunum", "Memnunum", "Kararsızım", "Memnun değilim"], ensure_ascii=False), g(12)))


ONERI_ORNEK = [
    # tur, alan, birim, baslik, metin, fayda, gizlilik, gonderen, gonderen_birim, durum, sorumlu, cevap, panoda, gun
    ("Fikir", "Müşteri deneyimi", "Saha Operasyon", "Çıkışta QR kodla ödeme",
     "Kapalı otopark çıkışlarında kasada beklemeyi azaltmak için bilet üzerindeki QR kodla mobilden ödeme yapılabilsin.",
     "Yoğun saatlerde çıkış kuyruğu kısalır, kasa personelinin yükü azalır.", "Açık", "Fatma Kılıç", "Saha Operasyon",
     "Değerlendiriliyor", "Bilgi Sistemleri", "Akıllı otopark projesi kapsamında fizibilitesi çalışılıyor.", 1, -9),
    ("Öneri", "Çalışma ortamı", "İdari İşler", "Saha ekipleri için kışlık mont yenilemesi",
     "Açık otoparklarda çalışan arkadaşların montları yıprandı; kış başlamadan yenilenmesini öneriyorum.",
     "Çalışan sağlığı ve kurumsal görünüm.", "Açık", "Emre Doğan", "Saha Operasyon",
     "Uygulamaya alındı", "İdari İşler", "Satın alma süreci başlatıldı, dağıtım Ocak ayının ilk haftası yapılacak.", 1, -20),
    ("Fikir", "Organizasyon ve süreçler", "İnsan Kaynakları", "Yeni başlayanlar için saha buddy programı",
     "Sahaya yeni başlayan arkadaşlara ilk iki hafta deneyimli bir çalışma arkadaşının eşlik etmesi.",
     "Uyum süresi kısalır, ilk aylardaki işten ayrılmalar azalır.", "Açık", "Hakan Arslan", "Saha Operasyon",
     "Kabul edildi", "İnsan Kaynakları", "2027 ilk çeyreğinde pilot olarak Avrupa bölgesinde başlatılacak.", 1, -15),
    ("Öneri", "Bilgi sistemleri", "Bilgi Sistemleri", "Vardiya planının mobilden görülmesi",
     "Vardiya planı şu an WhatsApp gruplarından paylaşılıyor. Saha uygulamasında görülebilirse karışıklık azalır.",
     "Yanlış vardiya ve iletişim kopukluğu azalır.", "Anonim", "", "",
     "Alındı", "", "", 1, -2),
    ("Şikâyet", "Çalışma ortamı", "İdari İşler", "Servis güzergâhında gecikmeler",
     "Anadolu yakası akşam servisi son iki haftadır 20-25 dakika geç kalkıyor.",
     "", "Anonim", "", "", "Değerlendiriliyor", "İdari İşler", "Servis firmasıyla görüşüldü, güzergâh gözden geçiriliyor.", 0, -6),
]


def yukle_oneriler(con):
    import secrets
    for r in ONERI_ORNEK:
        tur, alan, birim, baslik, metin, fayda, giz, gon, gbirim, durum, sor, cevap, pano, gun = r
        kod = f"ÖŞ-{secrets.randbelow(9000) + 1000}-{secrets.token_hex(2).upper()}"
        con.execute("INSERT INTO oneriler (tur,alan,birim,baslik,metin,fayda,gizlilik,gonderen,gonderen_birim,"
                    "takip_kodu,durum,sorumlu,cevap,panoda,tarih,guncelleme) VALUES (?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?)",
                    (tur, alan, birim, baslik, metin, fayda, giz, gon, gbirim, kod, durum, sor, cevap, pano,
                     z(gun, "10:15"), z(gun + 1, "16:40") if cevap else z(gun, "10:15")))
    destek = {1: ["Murat Kaya", "Serkan Bulut", "Zeynep Koç", "Okan Yalın", "Emre Doğan", "Yusuf Er", "Tolga Sezer"],
              2: ["Fatma Kılıç", "Serkan Bulut", "Yusuf Er", "Hakan Arslan"],
              3: ["Merve Ateş", "Murat Kaya", "Fatma Kılıç", "Emre Doğan", "Ayşe Demir"],
              4: ["Fatma Kılıç", "Hakan Arslan", "Emre Doğan", "Serkan Bulut", "Murat Kaya", "Yusuf Er"]}
    for oid, kisiler in destek.items():
        for k in kisiler:
            con.execute("INSERT OR IGNORE INTO oneri_destek VALUES (?,?)", (oid, k))
    con.execute("INSERT INTO oneri_yorum (oneri_id,yazan,metin,tarih) VALUES (?,?,?,?)",
                (1, "Okan Yalın", "Çağrı merkezine en çok gelen konulardan biri çıkıştaki bekleme, destekliyorum.", z(-8, "11:20")))
    con.execute("INSERT INTO oneri_yorum (oneri_id,yazan,metin,tarih) VALUES (?,?,?,?)",
                (4, "Serkan Bulut", "Anadolu bölgesinde de aynı sorunu yaşıyoruz.", z(-1, "09:05")))
