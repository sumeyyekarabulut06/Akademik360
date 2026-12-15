# Akademik360 – Üniversite Akademik Yönetim ve Analiz Sistemi

## Proje Hakkında

Akademik360, üniversitelerdeki akademik süreçlerin yönetilmesini ve analiz edilmesini sağlayan Flask ve MySQL tabanlı bir web uygulamasıdır.

Sistem; öğrenci, akademisyen ve yönetici rollerine göre farklı işlemler sunar. Ders kayıtları, sınav notları, devamsızlık bilgileri ve akademik raporlar tek bir platform üzerinden yönetilebilir.

## Canlı Erişim

- **Canlı Uygulama:** https://akademik360-production.up.railway.app
- **Sağlık Kontrolü:** https://akademik360-production.up.railway.app/health

## Kullanılan Teknolojiler

- Python 3.11
- Flask
- MySQL 8.0
- HTML5, CSS3, JavaScript ve Bootstrap 5
- Flask-WTF ve Werkzeug
- pytest
- Ruff
- Gunicorn
- Docker
- GitHub Actions
- Railway

## Kullanıcı Rolleri

### Öğrenci

- Kişisel akademik bilgilerini görüntüleme
- Ders kayıt ve iptal işlemleri
- Sınav notlarını görüntüleme
- Devamsızlık bilgilerini takip etme
- GANO ve akademik istatistiklerini görüntüleme

### Akademisyen

- Sorumlu olduğu dersleri görüntüleme
- Derslerine kayıtlı öğrencileri inceleme
- Sınav notu girme ve güncelleme

### Yönetici

- Kullanıcı oluşturma ve hesap yönetimi
- Öğrenci ve akademisyen profillerini yönetme
- Ders, dönem ve ders açılışlarını yönetme
- Akademik başarı raporlarını görüntüleme

## Veritabanı

MySQL 8.0 üzerinde tasarlanan veritabanında 13 temel tablo bulunmaktadır:

- Roller
- Kullanicilar
- Fakulteler
- Bolumler
- Ogrenciler
- Akademisyenler
- Dersler
- Donemler
- DersAcilislari
- DersKayitlari
- Sinavlar
- Notlar
- Devamsizliklar

Veritabanında ayrıca ilişkisel kısıtlar, tetikleyiciler, görünümler, saklı yordamlar ve kullanıcı tanımlı fonksiyonlar bulunmaktadır.

EER diyagramı `docs/akademik360_eer.png` konumundadır.

## Proje Yapısı

```text
Akademik360_Teslim/
├── .github/
│   └── workflows/
│       └── ci.yml
├── docs/
│   ├── 01_PRD.md
│   ├── 02_ARCHITECTURE.md
│   ├── 03_AI_WORKFLOW.md
│   ├── 04_TEST_REPORT.md
│   └── akademik360_eer.png
├── src/
│   ├── __init__.py
│   ├── app.py
│   └── config.py
├── static/
│   ├── css/
│   │   └── style.css
│   └── js/
│       └── script.js
├── templates/
│   ├── academic_dashboard.html
│   ├── admin_dashboard.html
│   ├── login.html
│   └── student_dashboard.html
├── tests/
│   ├── test_ders_ve_not.py
│   └── test_project.py
├── .dockerignore
├── .env.example
├── .gitignore
├── AGENTS.md
├── Dockerfile
├── README.md
├── SUBMISSION.json
├── akademik360.sql
├── app.py
├── config.py
└── requirements.txt
```

## Kurulum

### 1. Depoyu klonlayın

```bash
git clone https://github.com/sumeyyekarabulut06/Akademik360.git
cd Akademik360
```

### 2. Sanal ortam oluşturun

Windows PowerShell:

```powershell
python -m venv .venv
.\.venv\Scripts\Activate.ps1
```

### 3. Bağımlılıkları yükleyin

```bash
pip install -r requirements.txt
```

### 4. Ortam değişkenlerini ayarlayın

`.env.example` dosyasını temel alarak `.env` dosyası oluşturun ve MySQL bağlantı bilgilerinizi girin.

`.env` dosyasını GitHub'a yüklemeyin.

### 5. MySQL veritabanını hazırlayın

MySQL ortamınızda `akademik360.sql` dosyasını çalıştırarak veritabanını oluşturun.

### 6. Uygulamayı çalıştırın

```bash
python -m src.app
```

Uygulama yerel ortamda 5000 portunda çalışır.

Sağlık kontrolü:

```text
http://localhost:5000/health
```

## Test ve Kod Kalitesi

Testleri çalıştırmak için:

```bash
python -m pytest tests/ -v
```

Python sözdizimi kontrolü:

```bash
python -m compileall -q src tests
```

Ruff kontrolü:

```bash
ruff check src tests --select E9,F63,F7,F82
```

GitHub Actions, push ve pull request işlemlerinde otomatik sözdizimi, lint ve test kontrollerini çalıştırır.

## Docker ile Çalıştırma

Docker imajını oluşturun:

```bash
docker build -t akademik360 .
```

Konteyneri çalıştırın:

```bash
docker run --env-file .env -p 5000:5000 akademik360
```

MySQL sunucusunun konteyner tarafından erişilebilir olması gerekir. Docker içindeki `localhost` adresi ana bilgisayarı değil konteyneri ifade eder; bağlantı ayarınızı ortamınıza göre yapın.

## Dokümantasyon

- [Ürün Gereksinimleri](docs/01_PRD.md)
- [Sistem Mimarisi](docs/02_ARCHITECTURE.md)
- [YZ Geliştirme Süreci](docs/03_AI_WORKFLOW.md)
- [Test Raporu](docs/04_TEST_REPORT.md)

## Geliştirici

**Sümeyye Karabulut**

GitHub: [sumeyyekarabulut06](https://github.com/sumeyyekarabulut06)

## Lisans

Bu proje akademik eğitim ve bireysel proje çalışması kapsamında geliştirilmiştir.
