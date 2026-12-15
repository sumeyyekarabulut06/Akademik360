# 4. Test Raporu

## Test Stratejisi

Akademik360 projesinde uygulamanın temel yapısını, Python kodlarının sözdizimini, kod kalitesini, temel HTTP yanıtlarını ve Docker ortamında çalışmasını doğrulamak amacıyla otomatik ve manuel kontroller kullanılmaktadır.

Test stratejisi beş temel bölümden oluşmaktadır:

1. **Proje yapısı testleri:** Gerekli dosya ve klasörlerin varlığı pytest ile kontrol edilir.
2. **Sözdizimi kontrolü:** Python dosyaları `compileall` ile kontrol edilir.
3. **Kod kalite kontrolü:** Ruff kullanılarak kritik kod hataları taranır.
4. **Uygulama testleri:** Flask test client kullanılarak ana sayfa ve `/health` uç noktası kontrol edilir.
5. **Docker testleri:** Docker imajı oluşturulur, container başlatılır ve uygulamanın sağlık kontrolü gerçekleştirilir.

## Çalıştırma Komutları

Proje sanal ortamı etkinleştirildikten sonra aşağıdaki komutlar kullanılabilir:

```powershell
# Bağımlılıkları yükleme
pip install -r requirements.txt

# Python sözdizimi kontrolü
python -m compileall -q src tests

# Ruff kod kalite kontrolü
ruff check src tests --select E9,F63,F7,F82

# Otomatik testleri çalıştırma
python -m pytest -v tests/

# Docker imajını oluşturma
docker build -t akademik360:test .

# Docker container başlatma
docker run -d --name akademik360-test -p 5001:5000 -e SECRET_KEY=docker-test-secret akademik360:test

# Docker container günlüklerini görüntüleme
docker logs akademik360-test

# Container sağlık kontrolü
Invoke-RestMethod http://localhost:5001/health

# Test container'ını kaldırma
docker rm -f akademik360-test
```

## Test Sonuçları

15 Aralık 2026 tarihinde gerçekleştirilen kontrollerin sonuçları:

| Kontrol | Sonuç |
|---|---|
| Python sözdizimi kontrolü | Başarılı |
| Ruff lint kontrolü | Başarılı |
| Proje dosyalarının varlığı | Başarılı |
| Gerekli klasörlerin varlığı | Başarılı |
| Flask `/health` endpoint testi | Başarılı |
| Flask ana sayfa testi | Başarılı |
| pytest | 10 test başarılı |
| Docker imaj oluşturma | Başarılı |
| Docker container başlatma | Başarılı |
| Docker üzerinden `/health` kontrolü | Başarılı |
| Docker başlangıç logları | Başarılı |

### pytest Çıktısı

```text
10 passed in 0.72s
```

### Ruff Çıktısı

```text
All checks passed!
```

### Docker Sağlık Kontrolü

```text
status
------
ok
```

Docker imajı `akademik360:test` etiketiyle başarıyla oluşturulmuştur. Container, 5001 portundan erişilecek şekilde başlatılmıştır. Gunicorn başarıyla çalışmış ve `/health` uç noktası `ok` yanıtı vermiştir. Test sonrasında container kaldırılmıştır.

### CI/CD Test Sonucu

GitHub Actions üzerinde test iş akışı çalıştırılmış ve ilgili Pull Request için kontroller başarılı olmuştur.

## Bilinen Kısıtlar

- Otomatik testler temel proje yapısını, ders kayıt işlemlerini, not doğrulamasını ve bazı HTTP uç noktalarını kapsamaktadır.
- Otomatik veritabanı testleri izole bir test veritabanı ortamı gerektirmektedir.
- Docker testi kapsamında imaj oluşturma, container başlatma ve sağlık kontrolü doğrulanmıştır.
- Performans ve yük testleri gerçekleştirilmemiştir.
- Test kapsamı zaman içinde yeni senaryolarla genişletilebilir.

## Sonuç

Projenin Python sözdizimi, kod kalite kontrolleri, otomatik testleri, Flask sağlık kontrolü ve Docker üzerinde çalışması başarıyla doğrulanmıştır. GitHub Actions CI iş akışında da başarılı test sonucu alınmıştır. Canlı ortamda öğrenci, akademisyen ve yönetici işlemleri ayrıca manuel olarak kontrol edilmiştir.