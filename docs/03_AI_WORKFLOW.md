# 3. Yapay Zekâ Destekli Geliştirme Süreci

## Kullanılan YZ Araçları

Akademik360 projesinin geliştirme, hata ayıklama, kod inceleme, dokümantasyon ve test süreçlerinde ChatGPT, Claude ve GitHub Copilot kullanılmıştır.

**ChatGPT:** Flask uygulamasının geliştirilmesi, modüler yapıya taşınması, ortam değişkenlerinin düzenlenmesi, sağlık kontrolü endpoint'inin eklenmesi, Docker yapılandırması, otomatik testlerin hazırlanması ve GitHub Actions CI sürecinin oluşturulması aşamalarında kullanılmıştır.

**Claude:** Türkçe karakter sorunlarının incelenmesi, veritabanı tetikleyicilerindeki hataların değerlendirilmesi ve dokümantasyon düzenlemelerinde yardımcı araç olarak kullanılmıştır.

**GitHub Copilot:** Kodlama sürecinde kod önerileri ve geliştirme sırasında yardımcı kod tamamlama desteği için kullanılmıştır.

YZ araçlarının ürettiği kod ve öneriler doğrudan, kontrol edilmeden kabul edilmemiştir. Öneriler proje gereksinimleri, mevcut kaynak kod, veritabanı yapısı ve test sonuçları dikkate alınarak değerlendirilmiştir. Nihai kararlar ve kod değişiklikleri geliştirici kontrolünde gerçekleştirilmiştir.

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

**İnsan müdahalesi:** Test çıktıları incelenmiş, başarılı ve başarısız kontroller değerlendirilmiştir. Testlerin yalnızca başarılı sonuç vermesi değil, uygulamanın gerçek iş kurallarını doğru şekilde kontrol etmesi de dikkate alınmıştır.

### 3. Mimari ve Dokümantasyon Kontrolü

YZ tarafından oluşturulan mimari ve dokümantasyon önerilerinin mevcut uygulamayla uyumlu olması gerektiği dikkate alınmıştır.

**İnsan müdahalesi:** Proje dosyaları, veritabanı yapısı, gerçek uygulama davranışları ve test sonuçları esas alınarak belgeler kontrol edilmiştir. Kodda bulunmayan özelliklerin dokümana eklenmemesine dikkat edilmiştir.

### 4. Yanlış Dosyanın Kontrol Edilmesi (Claude)

Claude, Türkçe karakter kontrolünde kök dizindeki eski `app.py` dosyasını inceleyip dosyanın temiz olduğunu söylemiştir. Uygulamanın çalıştırdığı `src/app.py` dosyasında ise bozuk satırlar bulunuyordu.

**Tespit ve düzeltme:** Proje klasörünün tamamı paylaşıldığında iki dosya karşılaştırılmış, `src/app.py` içindeki 95 satır düzeltilmiş ve testler yeniden çalıştırılmıştır.

### 5. Tetikleyicilerde Büyük-Küçük Harf Hatası

Tablo adlarıyla ilgili önceki düzeltme uygulama kodunu kapsamış, veritabanı tetikleyicileri ve saklı yordamlar büyük harfli adlarla kalmıştır. Linux üzerindeki MySQL bu adları farklı kabul ettiği için ders kaydı ve not işlemleri hata verebiliyordu.

**Tespit ve düzeltme:** Geçici bir veritabanında hata yeniden üretilmiş, SQL dosyaları düzeltilmiş, canlı veritabanında düzeltme betiği çalıştırılmış ve canlı sitede işlemler denenmiştir.

## Yapay Zekânın Geliştirme Sürecine Katkısı

Yapay zekâ araçları özellikle başlangıç kodlarının oluşturulması, hata mesajlarının yorumlanması, test senaryolarının hazırlanması ve dokümantasyonun düzenlenmesi aşamalarında geliştirme sürecini hızlandırmıştır.

Tekrarlayan yapılandırma işlemleri için örnek kodlar hazırlanmış, olası hata nedenleri daha hızlı değerlendirilmiş ve geliştiricinin doğrudan test ve doğrulamaya odaklanması sağlanmıştır. Böylece araştırma ve ilk taslak oluşturma aşamalarındaki iş yükü azaltılmıştır.

## Genel Değerlendirme

ChatGPT, Claude ve GitHub Copilot geliştirme sürecinde yardımcı araçlar olarak kullanılmıştır. Bu araçlar geliştirme sürecini desteklemiş olsa da nihai kod değişiklikleri, testlerin çalıştırılması, hata çıktılarının incelenmesi ve proje kararlarının verilmesi geliştirici kontrolünde gerçekleştirilmiştir.