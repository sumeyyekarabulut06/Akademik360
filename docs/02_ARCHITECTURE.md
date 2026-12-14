# 2. Sistem Mimarisi Dokümanı

## Sistem Mimarisi

Akademik360, Python Flask kullanılarak geliştirilmiş, MySQL ilişkisel veritabanıyla çalışan web tabanlı bir akademik yönetim uygulamasıdır.

Sistem üç temel katmandan oluşur:

1. **Sunum katmanı:** HTML, CSS, Bootstrap ve Jinja2 şablonları aracılığıyla kullanıcı arayüzünü sağlar.
2. **Uygulama katmanı:** Flask üzerinden kullanıcı isteklerini işler. Oturum yönetimi, rol kontrolü, ders kayıtları, not işlemleri ve raporlama bu katmanda gerçekleştirilir.
3. **Veri katmanı:** MySQL veritabanı, kullanıcı ve akademik süreçlere ait verileri ilişkisel biçimde saklar.

Uygulamada üç kullanıcı rolü bulunmaktadır:

- Öğrenci
- Akademisyen
- Yönetici (Admin)

Uygulama, üretim ortamında Gunicorn WSGI sunucusu üzerinden çalıştırılabilecek şekilde yapılandırılmıştır. Docker desteği ile uygulamanın farklı ortamlarda çalıştırılması hedeflenmiştir.

```mermaid
graph LR
    U[Tarayıcı] -->|HTTPS| G[Gunicorn]
    G --> F["Flask uygulaması (src/app.py)"]
    F --> T["Jinja2 şablonları"]
    F -->|mysql-connector-python| DB[("MySQL")]
    subgraph Railway
        G
        F
        T
        DB
    end
```

### Kullanılan Teknolojiler

| Teknoloji | Kullanım Amacı |
|---|---|
| Python 3.11 | Backend geliştirme |
| Flask | Web uygulaması çatısı |
| MySQL | İlişkisel veritabanı |
| mysql-connector-python | MySQL bağlantısı |
| HTML / CSS | Arayüz geliştirme |
| Bootstrap | Arayüz tasarımı |
| Jinja2 | Dinamik sayfa oluşturma |
| Flask-WTF | CSRF koruması |
| pytest | Otomatik test |
| Ruff | Kod kalite kontrolü |
| Gunicorn | WSGI sunucusu |
| Docker | Uygulama konteynerleştirme |
| GitHub Actions | CI süreçleri |

## Veritabanı Şeması (ERD)

Akademik360 veritabanı 13 temel tablodan oluşmaktadır. Aşağıdaki diyagram tablolar arasındaki temel ilişkileri kavramsal olarak göstermektedir.

```mermaid
erDiagram
    Roller ||--o{ Kullanicilar : "rol atar"
    Fakulteler ||--o{ Bolumler : "icerir"
    Kullanicilar ||--o| Ogrenciler : "ogrenci profili"
    Kullanicilar ||--o| Akademisyenler : "akademisyen profili"
    Bolumler ||--o{ Ogrenciler : "ogrencileri barindirir"
    Bolumler ||--o{ Akademisyenler : "akademisyenleri barindirir"
    Bolumler ||--o{ Dersler : "dersleri tanimlar"
    Dersler ||--o{ DersAcilislari : "acilir"
    Donemler ||--o{ DersAcilislari : "donemde acilir"
    Akademisyenler ||--o{ DersAcilislari : "ders verir"
    DersAcilislari ||--o{ DersKayitlari : "kayit alir"
    Ogrenciler ||--o{ DersKayitlari : "kayit yaptirir"
    DersAcilislari ||--o{ Sinavlar : "sinav tanimlar"
    Sinavlar ||--o{ Notlar : "notlari icerir"
    DersKayitlari ||--o{ Notlar : "not alir"
    DersKayitlari ||--o{ Devamsizliklar : "devamsizlik kaydi"
```

Veritabanındaki temel tablolar:

1. Roller
2. Kullanicilar
3. Fakulteler
4. Bolumler
5. Ogrenciler
6. Akademisyenler
7. Dersler
8. Donemler
9. DersAcilislari
10. DersKayitlari
11. Sinavlar
12. Notlar
13. Devamsizliklar

Veritabanında ayrıca veri bütünlüğünü destekleyen kısıtlar, tetikleyiciler, saklı yordamlar, fonksiyonlar ve görünümler bulunmaktadır.

## API Özeti

Uygulama, Flask route yapısı üzerinden HTTP isteklerini karşılamaktadır. Kullanıcı işlemleri oturum ve rol kontrolleriyle sınırlandırılmıştır.

| Uç Nokta | HTTP Metodu | Açıklama |
|---|---|---|
| `/` | GET | Giriş sayfasını görüntüler. |
| `/giris` | POST | Kullanıcı girişini gerçekleştirir. |
| `/cikis` | POST | Kullanıcı oturumunu sonlandırır. |
| `/ogrenci` | GET | Öğrenci panelini görüntüler. |
| `/akademisyen` | GET | Akademisyen panelini görüntüler. |
| `/health` | GET | Uygulamanın sağlık durumunu kontrol eder. |
| `/akademisyen` | POST | Sınav notu kaydeder veya günceller. |
| `/ogrenci/ders-kaydi/<ders_acilis_id>` | POST | Derse kayıt yapar. |
| `/ogrenci/ders-kaydi-sil/<ders_kayit_id>` | POST | Ders kaydını iptal eder. |
| `/admin` | GET | Yönetici panelini görüntüler. |
| `/admin/kullanici-ekle` | POST | Kullanıcı oluşturur. |
| `/admin/kullanici-durum/<kullanici_id>` | POST | Hesabı etkinleştirir veya pasifleştirir. |
| `/admin/ogrenci-profili-ekle` | POST | Öğrenci profili oluşturur. |
| `/admin/akademisyen-profili-ekle` | POST | Akademisyen profili oluşturur. |
| `/admin/ders-ekle` | POST | Ders ekler. |
| `/admin/ders-guncelle/<ders_id>` | POST | Ders bilgilerini günceller. |
| `/admin/ders-sil/<ders_id>` | POST | Açılışı olmayan dersi siler. |
| `/admin/ders-acilisi-ekle` | POST | Ders açılışı oluşturur. |
| `/admin/sinav-ekle` | POST | Sınav oluşturur. |

## Mimari Kararlar (ADR)

### ADR-001: Flask Kullanılması

**Durum:** Kabul edildi.

**Bağlam:** Projenin backend tarafında Python tabanlı, kolay geliştirilebilir bir web çatısına ihtiyaç duyulmuştur.

**Karar:** Flask kullanılmasına karar verilmiştir.

**Gerekçe:** Flask, modüler yapısı ve Python ekosistemiyle entegrasyon kolaylığı sayesinde proje gereksinimlerini karşılamaktadır.

### ADR-002: MySQL İlişkisel Veritabanı Kullanılması

**Durum:** Kabul edildi.

**Bağlam:** Öğrenci, ders, sınav, not ve devamsızlık verileri arasında tutarlı ilişkiler kurulması gerekmektedir.

**Karar:** MySQL kullanılmasına karar verilmiştir.

**Gerekçe:** İlişkisel veri modeli, yabancı anahtarlar, kısıtlar ve işlemler sayesinde akademik verilerin bütünlüğü korunabilmektedir.

### ADR-003: Rol Tabanlı Yetkilendirme

**Durum:** Kabul edildi.

**Bağlam:** Öğrencilerin, akademisyenlerin ve yöneticilerin farklı işlemlere erişmesi gerekmektedir.

**Karar:** Oturum tabanlı kimlik doğrulama ve rol kontrolü uygulanmıştır.

**Gerekçe:** Kullanıcıların yalnızca kendi rollerine uygun işlemleri gerçekleştirmesi ve yetkisiz erişimlerin engellenmesi amaçlanmıştır.
