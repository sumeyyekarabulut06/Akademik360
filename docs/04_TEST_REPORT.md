# 4. Test Raporu

## Test Stratejisi

Akademik360 projesinde uygulamanın temel yapısını, Python kodlarının sözdizimini, kod kalitesini, temel HTTP yanıtlarını, iş kurallarını ve Docker ortamında çalışmasını doğrulamak amacıyla otomatik ve manuel testler uygulanmıştır.

Test stratejisi beş temel bölümden oluşmaktadır:

1. **Proje yapısı testleri:** Gerekli dosya ve klasörlerin varlığı pytest ile kontrol edilir.
2. **Sözdizimi kontrolü:** Python dosyaları `compileall` ile kontrol edilir.
3. **Kod kalite kontrolü:** Ruff kullanılarak kritik kod hataları taranır.
4. **Uygulama ve iş kuralı testleri:** Flask test client ve pytest kullanılarak HTTP yanıtları, ders kayıt işlemleri, not doğrulamaları ve yetkilendirme kontrolleri test edilir.
5. **Docker testleri:** Docker imajı oluşturulur, container başlatılır ve uygulamanın sağlık kontrolü gerçekleştirilir.

Bunlara ek olarak öğrenci, akademisyen ve yönetici panellerindeki temel işlemler manuel olarak kontrol edilmiştir.

## Çalıştırma Komutları

Proje sanal ortamı etkinleştirildikten sonra aşağıdaki komutlar kullanılabilir:

```powershell
# Bağımlılıkları yükleme
pip install -r requirements.txt

# Python sözdizimi kontrolü
python -m compileall -q src tests

# Ruff kritik hata kontrolleri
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
| Ruff kritik hata kontrolü | Başarılı |
| Proje dosyalarının varlığı | Başarılı |
| Gerekli klasörlerin varlığı | Başarılı |
| Flask `/health` endpoint testi | Başarılı |
| Flask ana sayfa testi | Başarılı |
| Ders kayıt iş kuralları | Başarılı |
| Not doğrulama kontrolleri | Başarılı |
| Yetkisiz erişim kontrolü | Başarılı |
| pytest | 15 test başarılı |
| Docker imaj oluşturma | Başarılı |
| Docker container başlatma | Başarılı |
| Docker üzerinden `/health` kontrolü | Başarılı |

### pytest Çıktısı

```text
15 passed in 0.30s
```

Testler kapsamında proje dosyalarının ve gerekli klasörlerin varlığı, ana sayfa ve sağlık kontrolü, ders kayıt işlemleri, aynı derse tekrar kayıt ve aynı dersin başka bir şubesine kayıt yapılmasının engellenmesi, iptal edilmiş bir kaydın yeniden etkinleştirilmesi, kontenjan kontrolü, geçerli ve sınır (0 ve 100) notların kaydedilmesi, 0–100 aralığı dışındaki notların reddedilmesi ve yetkisiz erişim senaryoları doğrulanmıştır. Ders ve not testleri gerçek veritabanı yerine sahte (mock) bir veritabanı bağlantısı kullanır; testlerin iş kurallarındaki sınır hatalarını yakaladığı, koda bilinçli olarak hata eklenerek de denenmiştir.

### Ruff Çıktısı

```text
All checks passed!
```

Ruff kontrolünde `E9`, `F63`, `F7` ve `F82` hata kategorileri kullanılmıştır. Bu kontrol kritik kod hatalarını hedeflemektedir; tüm stil kurallarını kapsayan tam kapsamlı bir lint denetimi değildir.

### Docker Sağlık Kontrolü

```text
status
------
ok
```

Docker imajı `akademik360:test` etiketiyle başarıyla oluşturulmuştur. Container, 5001 portundan erişilecek şekilde başlatılmıştır. Gunicorn başarıyla çalışmış ve `/health` uç noktası `ok` yanıtı vermiştir. Test sonrasında container kaldırılmıştır.

### CI/CD Test Sonucu

GitHub Actions üzerinde tanımlanan CI iş akışı başarıyla çalıştırılmıştır.

CI sürecinde aşağıdaki kontroller otomatik olarak gerçekleştirilmiştir:

- Bağımlılıkların kurulması.
- Python sözdizimi kontrolü (`compileall`).
- Ruff kritik hata kontrolü.
- pytest otomatik testlerinin çalıştırılması.

15 Aralık 2026 tarihinde `main` dalındaki güncel commit için GitHub Actions kontrollerinin başarılı olduğu doğrulanmıştır.

## Bilinen Kısıtlar

- Otomatik testler temel proje yapısını, ders kayıt iş kurallarını, not doğrulamasını, yetkilendirmeyi ve bazı HTTP uç noktalarını kapsamaktadır.
- Ders ve not testleri gerçek veritabanı yerine sahte bağlantı kullanmaktadır. SQL sorguları ve MySQL tetikleyicileri izole bir test veritabanında otomatik olarak sınanmamıştır. Tetikleyicilerdeki tablo adı büyük-küçük harf hatası bu nedenle ancak canlı ortamda fark edilmiştir.
- Docker testi kapsamında imaj oluşturma, container başlatma ve sağlık kontrolü doğrulanmıştır.
- GitHub Actions CI iş akışı Docker imajı oluşturma ve canlı ortama dağıtım işlemini değil, sözdizimi, lint ve otomatik test kontrollerini gerçekleştirmektedir.
- Performans ve yük testleri gerçekleştirilmemiştir.
- Test kapsamı zaman içinde yeni senaryolarla genişletilebilir.

## Sonuç

Projenin Python sözdizimi, kritik kod kalite kontrolleri, otomatik testleri, Flask sağlık kontrolü ve Docker üzerinde çalışması başarıyla doğrulanmıştır.

GitHub Actions CI iş akışında da başarılı test sonucu alınmıştır. Canlı ortamda öğrenci, akademisyen ve yönetici işlemleri ayrıca manuel olarak kontrol edilmiştir. Böylece uygulamanın temel işlevleri hem otomatik testlerle hem de manuel kontrollerle değerlendirilmiştir.
