# AGENTS.md

## Proje Hakkında

Akademik360, üniversitelerin akademik süreçlerini yönetmek ve analiz etmek amacıyla Flask ve MySQL kullanılarak geliştirilmiş web tabanlı bir uygulamadır.

Uygulama üç kullanıcı rolünü destekler:

- Öğrenci
- Akademisyen
- Yönetici

Geliştirme sırasında mevcut çalışan özellikler korunmalı, yeni değişiklikler proje mimarisi ve gereksinimleriyle uyumlu olmalıdır.

## Teknoloji ve Sürüm

- Python 3.11
- Flask
- MySQL 8.0
- HTML5, CSS3, JavaScript
- Bootstrap 5
- Flask-WTF
- Werkzeug
- pytest
- Ruff
- Gunicorn
- Docker
- GitHub Actions
- Railway

## Proje Yapısı

- `src/`: Ana Flask uygulaması ve yapılandırma dosyaları.
- `templates/`: Kullanıcı arayüzü HTML şablonları.
- `static/`: CSS, JavaScript ve statik dosyalar.
- `tests/`: Otomatik testler.
- `docs/`: Proje dokümantasyonu ve EER diyagramı.
- `.github/workflows/`: GitHub Actions CI yapılandırması.
- `akademik360.sql`: Veritabanı şeması ve SQL nesneleri.
- `Dockerfile`: Uygulamanın konteyner yapılandırması.
- `requirements.txt`: Python bağımlılıkları.

Uygulamanın ana giriş noktası `src/app.py` dosyasıdır. Üretim ortamında Gunicorn ile `src.app:app` kullanılır.

## Geliştirme Kuralları

1. Mevcut çalışan özellikleri gereksiz yere değiştirme veya kaldırma.
2. Veritabanı bağlantı bilgilerini ve gizli anahtarları kaynak koduna yazma.
3. Gizli bilgileri `.env` dosyasında tut ve bu dosyayı Git'e ekleme.
4. `.env.example` dosyasındaki örnek değerleri gerçek gizli bilgilerle değiştirme.
5. Veritabanı işlemlerinde transaction ve veri bütünlüğünü koru.
6. Kullanıcı işlemlerinde rol tabanlı yetkilendirmeyi koru.
7. Öğrencilerin aynı dersin farklı şubelerine birden fazla aktif kaydını engelle.
8. Ders kontenjanı dolduğunda yeni kayıt yapılmasını engelle.
9. Sınav notlarının 0–100 aralığında olmasını sağla.
10. Öğrenci GANO değerinin 0–4 aralığında kalmasını koru.
11. Kullanıcı girdilerini doğrula ve uygun hata mesajları üret.
12. Kod değişikliklerinden sonra ilgili otomatik testleri çalıştır.
13. Python kodlarında mevcut Ruff kontrollerini uygula.
14. Veritabanı değişikliklerinde SQL dosyası, uygulama kodu ve dokümantasyonun tutarlılığını kontrol et.
15. Dokümantasyonu gerçek uygulama özellikleriyle uyumlu tut.
16. Test, yedek ve geçici dosyaları gereksiz yere kaynak koda ekleme.
17. Çalıştığı doğrulanmamış özellikleri tamamlanmış gibi belgeleme.

## Test Komutları

Kod değişikliklerinden sonra aşağıdaki kontroller çalıştırılmalıdır:

```powershell
python -m compileall -q src tests
ruff check src tests --select E9,F63,F7,F82
python -m pytest tests/ -v
```

Testler başarısız olduğunda hata nedenini incelemeden değişiklikleri tamamlanmış kabul etme.

## Uygulamayı Çalıştırma

Geliştirme ortamında:

```powershell
python -m src.app
```

Üretim ortamında Gunicorn kullanılır:

```bash
gunicorn --bind 0.0.0.0:${PORT:-5000} src.app:app
```

Sağlık kontrolü `/health` endpoint'i üzerinden yapılır.

## Yapay Zekâ Kullanımı

Yapay zekâ tarafından önerilen kodlar doğrudan kabul edilmemelidir.

Önerilen değişiklikler:

- Proje gereksinimleriyle karşılaştırılmalı.
- Mevcut kod ve veritabanı yapısıyla uyumu kontrol edilmeli.
- Güvenlik ve veri bütünlüğü açısından incelenmeli.
- İlgili testlerle doğrulanmalı.
- Gerektiğinde dokümantasyonla tutarlı hâle getirilmelidir.

Son karar ve kod değişikliklerinin doğrulanması geliştiricinin sorumluluğundadır.