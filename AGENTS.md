# AGENTS.md

## Proje Hakkında

Bu proje, Flask ve MySQL kullanılarak geliştirilen Akademik360 üniversite akademik yönetim sistemidir.

## Teknoloji ve Sürüm

- Python 3.11
- Flask
- MySQL
- pytest
- Ruff
- Gunicorn
- Docker

## Proje Yapısı

- `src/`: Flask uygulaması ve yapılandırma dosyaları.
- `templates/`: HTML şablonları.
- `static/`: CSS, JavaScript ve statik dosyalar.
- `tests/`: Otomatik testler.
- `docs/`: Proje dokümantasyonu ve ER diyagramı.
- `.github/workflows/`: GitHub Actions CI yapılandırması.

## Geliştirme Kuralları

1. Mevcut çalışan özellikleri gereksiz yere değiştirme.
2. Veritabanı bağlantı bilgilerini kaynak koduna yazma.
3. Gizli bilgileri `.env` dosyasında tut ve Git'e ekleme.
4. Veritabanı işlemlerinde veri bütünlüğünü koru.
5. Kullanıcı işlemlerinde rol tabanlı yetkilendirmeyi koru.
6. Kod değişikliklerinden sonra ilgili testleri çalıştır.
7. Python kodlarında Ruff kontrollerini uygula.
8. Dokümantasyonu gerçek uygulama özellikleriyle uyumlu tut.

## Test Komutları

```powershell
python -m compileall -q src tests
ruff check src tests --select E9,F63,F7,F82
python -m pytest tests/ -v
```

## Uygulamayı Çalıştırma

```powershell
python -m src.app
```

Üretim ortamında Gunicorn kullanılır:

```bash
gunicorn --bind 0.0.0.0:5000 src.app:app
```

## Yapay Zekâ Kullanımı

Yapay zekâ tarafından önerilen kodlar doğrudan kabul edilmemeli; geliştirici tarafından incelenmeli, test edilmeli ve proje gereksinimleriyle karşılaştırılmalıdır.