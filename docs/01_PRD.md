# 1. Ürün Gereksinimleri Dokümanı (PRD)

## Problem

Üniversitelerde öğrenci kayıtları, ders açılışları, sınav notları ve devamsızlık bilgilerinin farklı ortamlarda yönetilmesi süreçleri zorlaştırabilmektedir. Akademik360, bu akademik süreçleri tek bir web uygulaması üzerinden yönetmek ve akademik verileri analiz edebilmek amacıyla geliştirilmiştir.

## Hedef Kitle

- **Öğrenciler:** Derslerini, sınav notlarını, devamsızlık bilgilerini ve akademik ortalamalarını takip etmek isteyen kullanıcılar.
- **Akademisyenler:** Sorumlu oldukları dersleri, sınavları ve öğrenci notlarını yönetmek isteyen kullanıcılar.
- **Yöneticiler:** Kullanıcı, bölüm, ders, dönem ve ders açılış işlemlerini yönetmek ve akademik raporları incelemek isteyen kullanıcılar.

## Kullanıcı Hikayeleri

- Bir öğrenci olarak sisteme giriş yapmak, kayıtlı olduğum dersleri ve notlarımı görüntülemek istiyorum.
- Bir öğrenci olarak açık dersleri incelemek ve uygun derslere kayıt olmak istiyorum.
- Bir öğrenci olarak devamsızlık bilgilerimi ve akademik ortalamamı takip etmek istiyorum.
- Bir akademisyen olarak sorumlu olduğum dersleri görüntülemek ve sınav notu girmek istiyorum.
- Bir yönetici olarak kullanıcı, öğrenci ve akademisyen kayıtlarını yönetmek istiyorum.
- Bir yönetici olarak dersleri, dönemleri ve ders açılışlarını yönetmek istiyorum.
- Bir yönetici olarak akademik başarı raporlarını incelemek istiyorum.

## MVP Kapsamı

- Flask tabanlı web uygulaması.
- MySQL ilişkisel veritabanı entegrasyonu.
- Öğrenci, akademisyen ve yönetici rollerine göre yetkilendirme.
- Güvenli oturum ve giriş işlemleri.
- Öğrenci ders kayıt ve iptal işlemleri.
- Sınav ve not yönetimi.
- Devamsızlık takibi.
- Akademik ortalama hesaplama ve raporlama.
- Yönetici paneli üzerinden temel akademik veri yönetimi.
- Veritabanı bütünlüğünü koruyan kısıtlar ve işlemler.
- `/health` sağlık kontrolü uç noktası.
- Otomatik test ve kod kalite kontrolü.

## Kapsam Dışı

- Üniversitelerin mevcut öğrenci bilgi sistemleriyle canlı entegrasyon.
- Mobil uygulama geliştirilmesi.
- Çevrim içi ödeme ve harç işlemleri.
- E-Devlet veya merkezi kimlik doğrulama entegrasyonu.
- Gerçek zamanlı bildirim ve mesajlaşma sistemi.
- Makine öğrenmesi ile öğrenci başarısı tahmini.
