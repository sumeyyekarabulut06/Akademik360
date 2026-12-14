# 3. Yapay Zekâ Destekli Geliştirme Süreci

## Kullanılan YZ Araçları

Projenin geliştirme, hata ayıklama, dokümantasyon ve test süreçlerinde ChatGPT kullanılmıştır. Türkçe karakter düzeltmeleri, veritabanı tetikleyici hatasının incelenmesi ve belge güncellemeleri için ayrıca Claude (sohbet arayüzü) kullanılmıştır.

ChatGPT'den aşağıdaki konularda destek alınmıştır:

- Flask uygulamasının modüler bir yapıya taşınması.
- Uygulama yapılandırmasının ve ortam değişkenlerinin düzenlenmesi.
- `/health` sağlık kontrolü uç noktasının eklenmesi.
- Dockerfile ve Docker çalışma yapılandırmasının hazırlanması.
- pytest ile temel otomatik testlerin oluşturulması.
- Ruff ile kod kalite kontrolünün yapılandırılması.
- GitHub Actions CI iş akışının hazırlanması.
- Proje dokümantasyonunun oluşturulması.
- Hata mesajlarının incelenmesi ve çözüm önerilerinin değerlendirilmesi.

YZ çıktıları doğrudan ve kontrol edilmeden kabul edilmemiş; öneriler proje kodu, gereksinimler ve test sonuçları dikkate alınarak değerlendirilmiştir.

## Başarılı Prompt Örnekleri

### Örnek 1: Flask Uygulamasının Modüler Yapıya Taşınması

**Prompt:**

"Mevcut Flask uygulamamı ayrı bir `src` klasörüne taşıyorum. Template ve static klasörlerinin kök dizinde kalmasını sağlayarak uygulama yollarını düzenlememe yardımcı ol."

**Sonuç:**

Uygulama içindeki şablon ve statik dosya yolları düzenlenmiş, Flask uygulamasının `src.app` üzerinden çalıştırılması sağlanmıştır.

### Örnek 2: Sağlık Kontrolü Uç Noktası

**Prompt:**

"Flask uygulamama `/health` endpoint'i eklemek istiyorum. Test client ile HTTP 200 ve JSON yanıtı döndürdüğünü nasıl doğrulayabilirim?"

**Sonuç:**

Sağlık kontrolü uç noktası eklenmiş ve Flask test client üzerinden başarılı yanıt verdiği doğrulanmıştır.

### Örnek 3: Otomatik Test ve CI

**Prompt:**

"Python 3.11 kullanan Flask projem için pytest ve Ruff kontrollerini GitHub Actions üzerinde çalıştıracak bir CI iş akışı hazırla."

**Sonuç:**

GitHub Actions iş akışı oluşturulmuş; bağımlılık kurulumu, Python sözdizimi kontrolü, Ruff lint kontrolü ve pytest adımları eklenmiştir.

## YZ Hataları ve İnsan Müdahalesi

Geliştirme sürecinde yapay zekâ tarafından önerilen kodlar ve yapılandırmalar test edilerek kontrol edilmiştir.

### 1. Hatalı Girinti ve Değişken Kapsamı

Ruff kontrolü sırasında `src/app.py` dosyasında `F821 Undefined name` hatası tespit edilmiştir.

Hatanın nedeni, `except mysql.connector.Error as hata:` bloğunda tanımlanan `hata` değişkeninin blok dışında kullanılmasıdır.

**İnsan müdahalesi:** İlgili kod bölümü incelenmiş, `print` ve hata yanıtı işlemleri doğru girintiyle `except` bloğunun içine alınmıştır. Ardından Ruff kontrolü tekrar çalıştırılmış ve başarılı sonuç alınmıştır.

### 2. Testlerle Doğrulama

Oluşturulan temel proje testleri çalıştırılmış ve dosya yapısı ile gerekli klasörlerin varlığı doğrulanmıştır.

**İnsan müdahalesi:** Test çıktıları incelenmiş, başarılı ve başarısız kontroller değerlendirilmiştir.

### 3. Mimari ve Dokümantasyon Kontrolü

YZ tarafından oluşturulan mimari ve dokümantasyon önerilerinin mevcut uygulamayla uyumlu olması gerektiği dikkate alınmıştır.

**İnsan müdahalesi:** Proje dosyaları, veritabanı yapısı ve gerçek uygulama davranışları esas alınarak belgelerin doğrulanması planlanmıştır.

### 4. Yanlış Dosyanın Kontrol Edilmesi (Claude)

Claude, Türkçe karakter kontrolünde kök dizindeki eski `app.py` dosyasını inceleyip dosyanın temiz olduğunu söylemiştir. Uygulamanın çalıştırdığı `src/app.py` dosyasında ise bozuk satırlar bulunuyordu.

**Tespit ve düzeltme:** Proje klasörünün tamamı paylaşıldığında iki dosya karşılaştırılmış, `src/app.py` içindeki 95 satır düzeltilmiş ve testler yeniden çalıştırılmıştır.

### 5. Tetikleyicilerde Büyük-Küçük Harf Hatası

Tablo adlarıyla ilgili önceki düzeltme uygulama kodunu kapsamış, veritabanı tetikleyicileri ve saklı yordamlar büyük harfli adlarla kalmıştır. Linux üzerindeki MySQL bu adları farklı kabul ettiği için ders kaydı ve not işlemleri hata verebiliyordu.

**Tespit ve düzeltme:** Geçici bir veritabanında hata yeniden üretilmiş, SQL dosyaları düzeltilmiş, canlı veritabanında düzeltme betiği çalıştırılmış ve canlı sitede işlemler denenmiştir.

## Genel Değerlendirme

ChatGPT ve Claude, geliştirme sürecinde yardımcı bir araç olarak kullanılmıştır. Nihai kod değişiklikleri, testlerin çalıştırılması, hata çıktılarının incelenmesi ve proje kararlarının verilmesi geliştirici kontrolünde gerçekleştirilmiştir.