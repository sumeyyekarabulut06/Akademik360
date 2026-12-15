from flask_wtf.csrf import CSRFProtect
from flask import Flask, render_template, request, session, redirect, url_for, abort, flash
from werkzeug.security import check_password_hash, generate_password_hash
from .config import Config
import mysql.connector
from functools import wraps
from pathlib import Path

BASE_DIR = Path(__file__).resolve().parent.parent

app = Flask(
    __name__,
    template_folder=str(BASE_DIR / 'templates'),
    static_folder=str(BASE_DIR / 'static')
)

app.config.from_object(Config)
app.logger.setLevel("INFO")
app.logger.info(
    "SECRET_KEY tanımlı mı: %s",
    bool(app.config.get("SECRET_KEY"))
)
@app.route("/health", methods=["GET"])
def health_check():
    return {"status": "ok"}, 200

def bildirim_goster(mesaj, hedef, kategori="warning"):
    flash(mesaj, kategori)
    return redirect(url_for(hedef))

app.config["SESSION_COOKIE_HTTPONLY"] = True
app.config["SESSION_COOKIE_SAMESITE"] = "Lax"
app.config["SESSION_COOKIE_SECURE"] = False  # Yerel HTTP geliştirme ortamı
app.config["PERMANENT_SESSION_LIFETIME"] = 1800

csrf = CSRFProtect(app)
@app.after_request
def guvenlik_basliklari(response):
    response.headers["Cache-Control"] = "no-store"
    return response

def rol_gerekli(izin_verilen_roller):
    def dekorator(fonksiyon):
        @wraps(fonksiyon)
        def kontrol(*args, **kwargs):
            if "kullanici_id" not in session:
                return redirect(url_for("ana_sayfa"))

            if session.get("rol") not in izin_verilen_roller:
                abort(403)

            return fonksiyon(*args, **kwargs)

        return kontrol
    return dekorator


def veritabani_baglantisi():
    try:
        return mysql.connector.connect(
            host=app.config["MYSQL_HOST"],
            user=app.config["MYSQL_USER"],
            password=app.config["MYSQL_PASSWORD"],
            database=app.config["MYSQL_DATABASE"],
            port=app.config["MYSQL_PORT"],
            use_pure=True
        )
    except mysql.connector.Error as hata:
        app.logger.error("Veritabanı bağlantı hatası: %s", hata)
        return None



@app.route("/")
def ana_sayfa():
    kullanici_id = session.get("kullanici_id")
    rol = session.get("rol")

    if not kullanici_id:
        return render_template("login.html")

    if rol == "Admin":
        return redirect(url_for("admin_paneli"))

    # Öğrenci veya akademisyen profilinin varlığını kontrol et
    if rol == "Ogrenci":
        tablo = "ogrenciler"
    elif rol == "Akademisyen":
        tablo = "akademisyenler"
    else:
        session.clear()
        return redirect(url_for("ana_sayfa"))

    baglanti = veritabani_baglantisi()

    if baglanti is None:
        return render_template(
        "login.html",
        hata="Yönetici paneli yüklenemedi. Veritabanına bağlanılamadı."
    ), 500

    imlec = baglanti.cursor(dictionary=True)

    try:
        sorgu = f"""
            SELECT 1
            FROM {tablo}
            WHERE KullaniciID = %s
            LIMIT 1
        """
        imlec.execute(sorgu, (kullanici_id,))
        profil = imlec.fetchone()

        if profil is None:
            session.clear()
            return redirect(url_for("ana_sayfa"))

        if rol == "Ogrenci":
            return redirect(url_for("ogrenci_paneli"))

        return redirect(url_for("akademisyen_paneli"))
    except mysql.connector.Error as hata:
        app.logger.exception("Yönetici paneli veritabanı hatası")
        return render_template(
            "login.html",
            hata="Yönetici paneli yüklenirken bir veritabanı hatası oluştu."
        ), 500

    finally:
        imlec.close()
        baglanti.close()

@app.route("/giris", methods=["POST"])
def giris():
    eposta = request.form.get("eposta", "").strip()
    sifre = request.form.get("sifre", "")

    if not eposta or not sifre:
        return render_template(
            "login.html",
            hata="E-posta ve şifre alanları boş bırakılamaz."
        ), 400

    baglanti = veritabani_baglantisi()

    if baglanti is None:
        return render_template(
            "login.html",
            hata="Veritabanına bağlanılamadı. Lütfen tekrar deneyin."
        ), 500

    imlec = baglanti.cursor(dictionary=True)

    try:
        imlec.execute("""
            SELECT
                k.KullaniciID,
                k.KullaniciAdi,
                k.SifreHash,
                k.AktifMi,
                r.RolAdi
            FROM kullanicilar k
            INNER JOIN roller r ON k.RolID = r.RolID
            WHERE k.Eposta = %s
        """, (eposta,))

        kullanici = imlec.fetchone()

        if kullanici is None:
            return render_template(
                "login.html",
                hata="E-posta veya şifre hatalı. Lütfen bilgilerinizi kontrol edin."
            ), 401

        if kullanici["AktifMi"] != 1:
            return render_template(
                "login.html",
                hata="Bu hesap aktif değil. Lütfen yöneticiyle iletişime geçin."
            ), 403

        try:
            sifre_dogru = check_password_hash(
                kullanici["SifreHash"],
                sifre
            )
        except (ValueError, TypeError):
            sifre_dogru = False

        if not sifre_dogru:
            return render_template(
                "login.html",
                hata="E-posta veya şifre hatalı. Lütfen bilgilerinizi kontrol edin."
            ), 401

        if kullanici["RolAdi"] not in [
            "Ogrenci", "Akademisyen", "Admin"
        ]:
            return render_template(
                "login.html",
                hata="Bu kullanıcı için geçerli bir rol tanımlanmamış."
            ), 403

        session.clear()
        session.permanent = True
        session["kullanici_id"] = kullanici["KullaniciID"]
        session["kullanici_adi"] = kullanici["KullaniciAdi"]
        session["rol"] = kullanici["RolAdi"]

        if kullanici["RolAdi"] == "Ogrenci":
            return redirect(url_for("ogrenci_paneli"))

        elif kullanici["RolAdi"] == "Akademisyen":
            return redirect(url_for("akademisyen_paneli"))

        return redirect(url_for("admin_paneli"))

    except mysql.connector.Error as hata:
        app.logger.exception("Giriş veritabanı hatası:")
        return render_template(
            "login.html",
            hata="Giriş sırasında bir sistem hatası oluştu. Lütfen tekrar deneyin."
        ), 500

    finally:
        imlec.close()
        baglanti.close()

@app.route("/ogrenci")
@rol_gerekli(["Ogrenci"])
def ogrenci_paneli():
    baglanti = veritabani_baglantisi()

    if baglanti is None:
        return render_template(
            "login.html",
            hata="Veritabanına bağlanılamadı. Lütfen daha sonra tekrar deneyin."
        ), 500

    imlec = baglanti.cursor(dictionary=True)

    try:
        # Öğrenci bilgileri
        imlec.execute("""
            SELECT
                o.OgrenciID,
                o.OgrenciNo,
                k.KullaniciAdi,
                o.Sinif,
                o.GANO,
                b.BolumAdi,
                f.FakulteAdi
            FROM ogrenciler o
            INNER JOIN kullanicilar k
                ON o.KullaniciID = k.KullaniciID
            INNER JOIN bolumler b
                ON o.BolumID = b.BolumID
            INNER JOIN fakulteler f
                ON b.FakulteID = f.FakulteID
            WHERE o.KullaniciID = %s
        """, (session["kullanici_id"],))

        ogrenci = imlec.fetchone()

        if ogrenci is None:
            return render_template(
                "login.html",
                hata="Bu hesaba ait öğrenci profili henüz oluşturulmamış. "
                     "Lütfen yöneticiden öğrenci profilinizi oluşturmasını isteyin."
            ), 403

        # Sınav notları
        imlec.execute("""
            SELECT
                d.DersKodu,
                d.DersAdi,
                s.SinavAdi,
                s.SinavTuru,
                n.Puan
            FROM derskayitlari dk
            INNER JOIN dersacilislari da
                ON dk.DersAcilisID = da.DersAcilisID
            INNER JOIN dersler d
                ON da.DersID = d.DersID
            INNER JOIN notlar n
                ON dk.DersKayitID = n.DersKayitID
            INNER JOIN sinavlar s
                ON n.SinavID = s.SinavID
            WHERE dk.OgrenciID = %s
            ORDER BY d.DersAdi, s.SinavTarihi
        """, (ogrenci["OgrenciID"],))

        notlar = imlec.fetchall()

        # Devamsızlık kayıtları
        imlec.execute("""
            SELECT
                d.DersKodu,
                d.DersAdi,
                dv.DevamsizGun,
                dv.DersSaati,
                dv.Durum,
                dv.Aciklama
            FROM derskayitlari dk
            INNER JOIN devamsizliklar dv
                ON dk.DersKayitID = dv.DersKayitID
            INNER JOIN dersacilislari da
                ON dk.DersAcilisID = da.DersAcilisID
            INNER JOIN dersler d
                ON da.DersID = d.DersID
            WHERE dk.OgrenciID = %s
            ORDER BY dv.DevamsizGun
        """, (ogrenci["OgrenciID"],))

        devamsizliklar = imlec.fetchall()

        # Akademik başarı istatistikleri
        imlec.execute("""
            SELECT
                o.GANO,
                COUNT(DISTINCT dk.DersKayitID) AS DersSayisi,
                COUNT(DISTINCT n.NotID) AS SinavSayisi,
                ROUND(AVG(n.Puan), 2) AS SinavOrtalama
            FROM ogrenciler o
            LEFT JOIN derskayitlari dk
                ON o.OgrenciID = dk.OgrenciID
            LEFT JOIN notlar n
                ON dk.DersKayitID = n.DersKayitID
            WHERE o.OgrenciID = %s
            GROUP BY o.OgrenciID, o.GANO
        """, (ogrenci["OgrenciID"],))

        basari = imlec.fetchone()

        # Aktif dönemde kayıt olunabilecek dersler
        imlec.execute("""
            SELECT
                da.DersAcilisID,
                d.DersKodu,
                d.DersAdi,
                d.AKTS,
                dn.AkademikYil,
                dn.DonemAdi,
                a.Unvan,
                k.KullaniciAdi AS Akademisyen,
                da.SubeKodu,
                da.Kontenjan,
                (
                    SELECT COUNT(*)
                    FROM derskayitlari dk2
                    WHERE dk2.DersAcilisID = da.DersAcilisID
                      AND dk2.KayitDurumu = 'Aktif'
                ) AS KayitliOgrenciSayisi
            FROM dersacilislari da
            INNER JOIN dersler d
                ON da.DersID = d.DersID
            INNER JOIN donemler dn
                ON da.DonemID = dn.DonemID
            INNER JOIN akademisyenler a
                ON da.AkademisyenID = a.AkademisyenID
            INNER JOIN kullanicilar k
                ON a.KullaniciID = k.KullaniciID
            WHERE dn.AktifMi = 1
              AND NOT EXISTS (
                    SELECT 1
                    FROM derskayitlari dk3
                    INNER JOIN dersacilislari da3
                        ON dk3.DersAcilisID = da3.DersAcilisID
                    WHERE dk3.OgrenciID = %s
                      AND da3.DersID = da.DersID
                      AND da3.DonemID = da.DonemID
                      AND dk3.KayitDurumu = 'Aktif'
              )
            ORDER BY d.DersKodu, da.SubeKodu
        """, (ogrenci["OgrenciID"],))

        acik_dersler = imlec.fetchall()

        # Öğrencinin aktif kayıtlı olduğu dersler
        imlec.execute("""
            SELECT
                dk.DersKayitID,
                d.DersKodu,
                d.DersAdi,
                d.AKTS,
                dn.AkademikYil,
                dn.DonemAdi,
                da.SubeKodu
            FROM derskayitlari dk
            INNER JOIN dersacilislari da
                ON dk.DersAcilisID = da.DersAcilisID
            INNER JOIN dersler d
                ON da.DersID = d.DersID
            INNER JOIN donemler dn
                ON da.DonemID = dn.DonemID
            WHERE dk.OgrenciID = %s
              AND dk.KayitDurumu = 'Aktif'
            ORDER BY dn.BaslangicTarihi DESC, d.DersKodu
        """, (ogrenci["OgrenciID"],))

        kayitli_dersler = imlec.fetchall()

        return render_template(
            "student_dashboard.html",
            ogrenci=ogrenci,
            notlar=notlar,
            devamsizliklar=devamsizliklar,
            basari=basari,
            acik_dersler=acik_dersler,
            kayitli_dersler=kayitli_dersler
        )

    except mysql.connector.Error as hata:
        app.logger.exception("Öğrenci paneli veritabanı hatası:")

        return render_template(
            "login.html",
            hata="Öğrenci paneli yüklenirken bir hata oluştu."
        ), 500

    finally:
        imlec.close()
        baglanti.close()

@app.route("/ogrenci/ders-kaydi/<int:ders_acilis_id>", methods=["POST"])
@rol_gerekli(["Ogrenci"])
def ders_kaydi_yap(ders_acilis_id):
    baglanti = veritabani_baglantisi()

    if baglanti is None:
        return render_template(
            "login.html",
            hata="Veritabanına bağlanılamadı. Ders kaydı gerçekleştirilemedi."
        ), 500

    imlec = baglanti.cursor(dictionary=True)

    try:
        # Öğrenci profilini bul ve işlemi sırala
        imlec.execute("""
            SELECT OgrenciID
            FROM ogrenciler
            WHERE KullaniciID = %s
            FOR UPDATE
        """, (session["kullanici_id"],))

        ogrenci = imlec.fetchone()

        if ogrenci is None:
            baglanti.rollback()
            return bildirim_goster(
                "Öğrenci profiliniz bulunamadı.",
                "ogrenci_paneli"
            )

        ogrenci_id = ogrenci["OgrenciID"]

        # Ders açılış bilgileri
        imlec.execute("""
            SELECT
                da.DersAcilisID,
                da.DersID,
                da.DonemID,
                da.Kontenjan,
                dn.AktifMi
            FROM dersacilislari da
            INNER JOIN donemler dn
                ON da.DonemID = dn.DonemID
            WHERE da.DersAcilisID = %s
            FOR UPDATE
        """, (ders_acilis_id,))

        ders = imlec.fetchone()

        if ders is None or ders["AktifMi"] != 1:
            baglanti.rollback()
            return bildirim_goster(
                "Bu ders için kayıt yapılamaz.",
                "ogrenci_paneli"
            )

        # Aynı şubede mevcut kayıt kontrolü
        imlec.execute("""
            SELECT DersKayitID, KayitDurumu
            FROM derskayitlari
            WHERE OgrenciID = %s
              AND DersAcilisID = %s
            FOR UPDATE
        """, (ogrenci_id, ders_acilis_id))

        eski_kayit = imlec.fetchone()

        if eski_kayit and eski_kayit["KayitDurumu"] == "Aktif":
            baglanti.rollback()
            return bildirim_goster(
                "Bu derse zaten kayıtlısınız.",
                "ogrenci_paneli"
            )

        # Aynı dersin başka şubesine kayıt kontrolü
        imlec.execute("""
            SELECT dk.DersKayitID
            FROM derskayitlari dk
            INNER JOIN dersacilislari da
                ON dk.DersAcilisID = da.DersAcilisID
            WHERE dk.OgrenciID = %s
              AND da.DersID = %s
              AND da.DonemID = %s
              AND da.DersAcilisID <> %s
              AND dk.KayitDurumu = 'Aktif'
            LIMIT 1
            FOR UPDATE
        """, (
            ogrenci_id,
            ders["DersID"],
            ders["DonemID"],
            ders_acilis_id
        ))

        ayni_ders_kaydi = imlec.fetchone()

        if ayni_ders_kaydi:
            baglanti.rollback()
            return bildirim_goster(
                "Bu dersin başka bir şubesine zaten kayıtlısınız.",
                "ogrenci_paneli"
            )

        # Kontenjan kontrolü
        imlec.execute("""
            SELECT COUNT(*) AS KayitSayisi
            FROM derskayitlari
            WHERE DersAcilisID = %s
              AND KayitDurumu = 'Aktif'
        """, (ders_acilis_id,))

        kayit_sayisi = imlec.fetchone()["KayitSayisi"]

        if kayit_sayisi >= ders["Kontenjan"]:
            baglanti.rollback()
            return bildirim_goster(
                "Dersin kontenjanı dolmuştur.",
                "ogrenci_paneli"
            )

        # Kayıt oluştur veya eski kaydı yeniden etkinleştir
        if eski_kayit:
            imlec.execute("""
                UPDATE derskayitlari
                SET KayitDurumu = 'Aktif',
                    KayitTarihi = CURRENT_TIMESTAMP
                WHERE DersKayitID = %s
            """, (eski_kayit["DersKayitID"],))
        else:
            imlec.execute("""
                INSERT INTO derskayitlari
                (OgrenciID, DersAcilisID, KayitDurumu)
                VALUES (%s, %s, 'Aktif')
            """, (ogrenci_id, ders_acilis_id))

        # Kayıtlı öğrenci sayısını güncelle
        imlec.execute("""
            UPDATE dersacilislari
            SET KayitliOgrenciSayisi = %s
            WHERE DersAcilisID = %s
        """, (kayit_sayisi + 1, ders_acilis_id))

        baglanti.commit()

        return bildirim_goster(
            "Ders kaydınız başarıyla oluşturuldu.",
            "ogrenci_paneli",
            "success"
        )

    except mysql.connector.Error as hata:
        baglanti.rollback()
        app.logger.exception("Ders kayıt hatası:")

        return bildirim_goster(
            "Ders kaydı sırasında bir veritabanı hatası oluştu.",
            "ogrenci_paneli"
        )

    finally:
        imlec.close()
        baglanti.close()

@app.route("/ogrenci/ders-kaydi-sil/<int:ders_kayit_id>", methods=["POST"])
@rol_gerekli(["Ogrenci"])
def ders_kaydi_sil(ders_kayit_id):
    baglanti = veritabani_baglantisi()

    if baglanti is None:
        return render_template(
            "login.html",
            hata="Veritabanına bağlanılamadı. Ders kaydı iptal edilemedi."
        ), 500

    imlec = baglanti.cursor(dictionary=True)

    try:
        imlec.execute("""
            SELECT dk.DersKayitID, dk.DersAcilisID
            FROM derskayitlari dk
            INNER JOIN ogrenciler o
                ON dk.OgrenciID = o.OgrenciID
            WHERE dk.DersKayitID = %s
              AND o.KullaniciID = %s
              AND dk.KayitDurumu = 'Aktif'
            FOR UPDATE
        """, (ders_kayit_id, session["kullanici_id"]))

        kayit = imlec.fetchone()

        if kayit is None:
            baglanti.rollback()
            return bildirim_goster(
                "İptal edilecek aktif ders kaydı bulunamadı.",
                "ogrenci_paneli"
            )

        # Kaydı iptal et
        imlec.execute("""
            UPDATE derskayitlari
            SET KayitDurumu = 'Iptal'
            WHERE DersKayitID = %s
        """, (ders_kayit_id,))

        # Kontenjan sayısını güncelle
        imlec.execute("""
            UPDATE dersacilislari
            SET KayitliOgrenciSayisi = (
                SELECT COUNT(*)
                FROM derskayitlari
                WHERE DersAcilisID = %s
                  AND KayitDurumu = 'Aktif'
            )
            WHERE DersAcilisID = %s
        """, (kayit["DersAcilisID"], kayit["DersAcilisID"]))

        baglanti.commit()

        return bildirim_goster(
            "Ders kaydınız başarıyla iptal edildi.",
            "ogrenci_paneli",
            "success"
        )

    except mysql.connector.Error as hata:
        baglanti.rollback()
        app.logger.exception("Ders kaydı iptal hatası:")

        return bildirim_goster(
            "Ders kaydı iptal edilirken bir veritabanı hatası oluştu.",
            "ogrenci_paneli"
        )

    finally:
        imlec.close()
        baglanti.close()

@app.route("/akademisyen", methods=["GET", "POST"])
@rol_gerekli(["Akademisyen"])
def akademisyen_paneli():
    baglanti = veritabani_baglantisi()

    if baglanti is None:
        return render_template(
            "login.html",
            hata="Veritabanına bağlanılamadı. Lütfen daha sonra tekrar deneyin."
        ), 500

    imlec = baglanti.cursor(dictionary=True)

    try:
        imlec.execute("""
            SELECT AkademisyenID
            FROM akademisyenler
            WHERE KullaniciID = %s
        """, (session["kullanici_id"],))

        akademisyen_kaydi = imlec.fetchone()

        if akademisyen_kaydi is None:
            return render_template(
                "login.html",
                hata="Bu hesaba ait akademisyen profili bulunamadı. "
                     "Lütfen yöneticiden akademisyen profilinizi oluşturmasını isteyin."
            ), 403

        akademisyen_id = akademisyen_kaydi["AkademisyenID"]

        # Sınav notu ekleme
        if request.method == "POST":
            try:
                ders_kayit_id = int(request.form.get("ders_kayit_id", ""))
                sinav_id = int(request.form.get("sinav_id", ""))
                puan = float(request.form.get("puan", ""))

                if not 0 <= puan <= 100:
                    return bildirim_goster(
                        "Not 0 ile 100 arasında olmalıdır.",
                        "akademisyen_paneli"
                    )

                imlec.execute("""
                    SELECT dk.DersKayitID
                    FROM derskayitlari dk
                    INNER JOIN dersacilislari da
                        ON dk.DersAcilisID = da.DersAcilisID
                    INNER JOIN sinavlar s
                        ON da.DersAcilisID = s.DersAcilisID
                    WHERE dk.DersKayitID = %s
                      AND s.SinavID = %s
                      AND da.AkademisyenID = %s
                      AND dk.KayitDurumu = 'Aktif'
                """, (ders_kayit_id, sinav_id, akademisyen_id))

                uygun_kayit = imlec.fetchone()

                if uygun_kayit is None:
                    return bildirim_goster(
                        "Bu öğrenci ve sınav için not girişi yetkiniz bulunmuyor.",
                        "akademisyen_paneli"
                    )

                imlec.execute("""
                    INSERT INTO notlar (DersKayitID, SinavID, Puan, Aciklama)
                    VALUES (%s, %s, %s, %s)
                    ON DUPLICATE KEY UPDATE
                        Puan = VALUES(Puan),
                        Aciklama = VALUES(Aciklama)
                """, (
                    ders_kayit_id,
                    sinav_id,
                    puan,
                    "Akademisyen panelinden girildi."
                ))

                baglanti.commit()
                return bildirim_goster(
                    "Sınav notu başarıyla kaydedildi.",
                    "akademisyen_paneli",
                    "success"
                )
            except (ValueError, TypeError):
                baglanti.rollback()
                return bildirim_goster(
                    "Lütfen geçerli bir öğrenci, sınav ve puan girin.",
                    "akademisyen_paneli"
                )

        # Akademisyen bilgileri
        imlec.execute("""
            SELECT
                k.KullaniciAdi,
                a.AkademisyenID,
                a.SicilNo,
                a.Unvan,
                b.BolumAdi
            FROM akademisyenler a
            INNER JOIN kullanicilar k
                ON a.KullaniciID = k.KullaniciID
            INNER JOIN bolumler b
                ON a.BolumID = b.BolumID
            WHERE a.KullaniciID = %s
        """, (session["kullanici_id"],))

        akademisyen = imlec.fetchone()

        # Verilen dersler
        imlec.execute("""
            SELECT
                da.DersAcilisID,
                d.DersKodu,
                d.DersAdi,
                d.AKTS,
                da.SubeKodu,
                da.Kontenjan,
                COUNT(DISTINCT dk.DersKayitID) AS KayitliOgrenciSayisi,
                dn.DonemAdi,
                dn.AkademikYil
            FROM dersacilislari da
            INNER JOIN dersler d
                ON da.DersID = d.DersID
            INNER JOIN donemler dn
                ON da.DonemID = dn.DonemID
            LEFT JOIN derskayitlari dk
                ON da.DersAcilisID = dk.DersAcilisID
                AND dk.KayitDurumu = 'Aktif'
            WHERE da.AkademisyenID = %s
            GROUP BY
                da.DersAcilisID, d.DersKodu, d.DersAdi,
                d.AKTS, da.SubeKodu, da.Kontenjan,
                dn.DonemAdi, dn.AkademikYil
            ORDER BY dn.AkademikYil DESC, d.DersAdi
        """, (akademisyen_id,))

        dersler = imlec.fetchall()

        # Kayıtlı öğrenciler
        imlec.execute("""
            SELECT
                d.DersKodu,
                d.DersAdi,
                o.OgrenciNo,
                k.KullaniciAdi,
                o.Sinif,
                o.GANO
            FROM dersacilislari da
            INNER JOIN dersler d
                ON da.DersID = d.DersID
            INNER JOIN derskayitlari dk
                ON da.DersAcilisID = dk.DersAcilisID
            INNER JOIN ogrenciler o
                ON dk.OgrenciID = o.OgrenciID
            INNER JOIN kullanicilar k
                ON o.KullaniciID = k.KullaniciID
            WHERE da.AkademisyenID = %s
              AND dk.KayitDurumu = 'Aktif'
            GROUP BY
                d.DersID,
                d.DersKodu,
                d.DersAdi,
                o.OgrenciID,
                o.OgrenciNo,
                k.KullaniciAdi,
                o.Sinif,
                o.GANO
            ORDER BY d.DersAdi, o.OgrenciNo
        """, (akademisyen_id,))

        ogrenciler = imlec.fetchall()

        # Not giriş formu için öğrenci ve sınav seçenekleri
        imlec.execute("""
            SELECT
                dk.DersKayitID,
                o.OgrenciNo,
                k.KullaniciAdi,
                d.DersKodu,
                d.DersAdi,
                s.SinavID,
                s.SinavAdi,
                s.SinavTuru
            FROM dersacilislari da
            INNER JOIN dersler d
                ON da.DersID = d.DersID
            INNER JOIN derskayitlari dk
                ON da.DersAcilisID = dk.DersAcilisID
            INNER JOIN ogrenciler o
                ON dk.OgrenciID = o.OgrenciID
            INNER JOIN kullanicilar k
                ON o.KullaniciID = k.KullaniciID
            INNER JOIN sinavlar s
                ON da.DersAcilisID = s.DersAcilisID
            WHERE da.AkademisyenID = %s
              AND dk.KayitDurumu = 'Aktif'
            ORDER BY d.DersAdi, o.OgrenciNo
        """, (akademisyen_id,))

        not_giris_secenekleri = imlec.fetchall()

        # Mevcut sınav notları
        imlec.execute("""
            SELECT
                d.DersKodu,
                d.DersAdi,
                o.OgrenciNo,
                k.KullaniciAdi,
                s.SinavAdi,
                s.SinavTuru,
                s.SinavTarihi,
                n.Puan
            FROM notlar n
            INNER JOIN derskayitlari dk
                ON n.DersKayitID = dk.DersKayitID
            INNER JOIN ogrenciler o
                ON dk.OgrenciID = o.OgrenciID
            INNER JOIN kullanicilar k
                ON o.KullaniciID = k.KullaniciID
            INNER JOIN sinavlar s
                ON n.SinavID = s.SinavID
            INNER JOIN dersacilislari da
                ON dk.DersAcilisID = da.DersAcilisID
            INNER JOIN dersler d
                ON da.DersID = d.DersID
            WHERE da.AkademisyenID = %s
            ORDER BY d.DersAdi, o.OgrenciNo, s.SinavTarihi
        """, (akademisyen_id,))

        sinav_notlari = imlec.fetchall()

        return render_template(
            "academic_dashboard.html",
            akademisyen=akademisyen,
            dersler=dersler,
            ogrenciler=ogrenciler,
            sinav_notlari=sinav_notlari,
            not_giris_secenekleri=not_giris_secenekleri
        )

    except mysql.connector.Error as hata:
        baglanti.rollback()
        app.logger.exception("Akademisyen paneli veritabanı hatası:")

        if request.method == "POST":
            return bildirim_goster(
                "Sınav notu kaydedilirken bir veritabanı hatası oluştu.",
                "akademisyen_paneli"
            )

        return render_template(
            "login.html",
            hata="Akademisyen paneli yüklenirken bir veritabanı hatası oluştu."
        ), 500
    finally:
        imlec.close()
        baglanti.close()
@app.route("/admin/sinav-ekle", methods=["POST"])
@rol_gerekli(["Admin"])
def sinav_ekle():
    ders_acilis_id = request.form.get("ders_acilis_id", "").strip()
    sinav_adi = request.form.get("sinav_adi", "").strip()
    sinav_turu = request.form.get("sinav_turu", "").strip()
    sinav_tarihi = request.form.get("sinav_tarihi", "").strip()
    etki_yuzdesi = request.form.get("etki_yuzdesi", "").strip()

    if not all([
        ders_acilis_id,
        sinav_adi,
        sinav_turu,
        sinav_tarihi,
        etki_yuzdesi
    ]):
        return bildirim_goster(
            "Tüm sınav alanlarını doldurmalısınız.",
            "admin_paneli"
        )

    try:
        ders_acilis_id = int(ders_acilis_id)
        etki_yuzdesi = float(etki_yuzdesi)

        if not 0 < etki_yuzdesi <= 100:
            return bildirim_goster(
                "Sınav etki yüzdesi 0 ile 100 arasında olmalıdır.",
                "admin_paneli"
            )

        from datetime import datetime
        datetime.strptime(sinav_tarihi, "%Y-%m-%d")

    except (ValueError, TypeError):
        return bildirim_goster(
            "Sınav bilgilerini kontrol edin.",
            "admin_paneli"
        )

    if sinav_turu not in ("Vize", "Final", "Bütünleme", "Quiz"):
        return bildirim_goster(
            "Geçersiz sınav türü.",
            "admin_paneli"
        )

    if len(sinav_adi) > 50:
        return bildirim_goster(
            "Sınav adı en fazla 50 karakter olabilir.",
            "admin_paneli"
        )

    baglanti = veritabani_baglantisi()

    if baglanti is None:
        return render_template(
            "login.html",
            hata="Veritabanına bağlanılamadı. Sınav oluşturulamadı."
        ), 500

    imlec = baglanti.cursor()

    try:
        imlec.execute("""
            SELECT DersAcilisID
            FROM dersacilislari
            WHERE DersAcilisID = %s
        """, (ders_acilis_id,))

        if imlec.fetchone() is None:
            return bildirim_goster(
                "Geçersiz ders açılışı. Lütfen tekrar kontrol edin.",
                "admin_paneli"
            )

        imlec.execute("""
            INSERT INTO sinavlar
            (DersAcilisID, SinavAdi, SinavTuru,
             SinavTarihi, EtkiYuzdesi)
            VALUES (%s, %s, %s, %s, %s)
        """, (
            ders_acilis_id,
            sinav_adi,
            sinav_turu,
            sinav_tarihi,
            etki_yuzdesi
        ))

        baglanti.commit()

        flash("Sınav başarıyla oluşturuldu.", "success")
        return redirect(url_for("admin_paneli"))

    except mysql.connector.Error as hata:
        baglanti.rollback()
        app.logger.exception("Sınav oluşturma hatası:")

        return bildirim_goster(
            "Sınav oluşturulurken bir veritabanı hatası oluştu.",
            "admin_paneli"
        )

    finally:
        imlec.close()
        baglanti.close()

@app.route("/admin")
@rol_gerekli(["Admin"])
def admin_paneli():
    if "kullanici_id" not in session or session.get("rol") != "Admin":
        return redirect(url_for("ana_sayfa"))

    baglanti = veritabani_baglantisi()

    if baglanti is None:
        return "Veritabanına bağlanılamadı."

    imlec = baglanti.cursor(dictionary=True)

    try:
        # Kullanıcı bilgileri
        imlec.execute("""
            SELECT
                KullaniciID,
                KullaniciAdi,
                Eposta,
                AktifMi,
                OlusturmaTarihi
            FROM kullanicilar
            ORDER BY KullaniciID
        """)
        kullanicilar = imlec.fetchall()

        # Öğrenci bilgileri
        imlec.execute("""
            SELECT
                o.OgrenciNo,
                k.KullaniciAdi,
                b.BolumAdi,
                o.Sinif,
                o.GANO
            FROM ogrenciler o
            INNER JOIN kullanicilar k
                ON o.KullaniciID = k.KullaniciID
            INNER JOIN bolumler b
                ON o.BolumID = b.BolumID
            ORDER BY o.OgrenciNo
        """)
        ogrenciler = imlec.fetchall()

        # Akademisyen bilgileri
        imlec.execute("""
            SELECT
                a.AkademisyenID,
                a.KullaniciID,
                a.SicilNo,
                k.KullaniciAdi,
                a.Unvan,
                b.BolumAdi
            FROM akademisyenler a
            INNER JOIN kullanicilar k
                ON a.KullaniciID = k.KullaniciID
            INNER JOIN bolumler b
                ON a.BolumID = b.BolumID
            ORDER BY a.SicilNo
        """)
        akademisyenler = imlec.fetchall()

        # Ders bilgileri
        imlec.execute("""
            SELECT
                DersID,
                BolumID,
                DersKodu,
                DersAdi,
                AKTS,
                TeorikSaat,
                UygulamaSaat,
                Aciklama
            FROM dersler
            ORDER BY DersKodu
        """)
        dersler = imlec.fetchall()

        # Dönem bilgileri
        imlec.execute("""
            SELECT
                DonemID,
                DonemAdi,
                AkademikYil,
                BaslangicTarihi,
                BitisTarihi,
                AktifMi
            FROM donemler
            ORDER BY BaslangicTarihi DESC
        """)
        donemler = imlec.fetchall()

        # Ders açılışları
        imlec.execute("""
            SELECT
                da.DersAcilisID,
                d.DersKodu,
                d.DersAdi,
                dn.AkademikYil,
                dn.DonemAdi,
                k.KullaniciAdi AS Akademisyen,
                da.SubeKodu,
                da.Kontenjan,
                da.KayitliOgrenciSayisi
            FROM dersacilislari da
            INNER JOIN dersler d
                ON da.DersID = d.DersID
            INNER JOIN donemler dn
                ON da.DonemID = dn.DonemID
            INNER JOIN akademisyenler a
                ON da.AkademisyenID = a.AkademisyenID
            INNER JOIN kullanicilar k
                ON a.KullaniciID = k.KullaniciID
            ORDER BY dn.BaslangicTarihi DESC, d.DersKodu, da.SubeKodu
        """)
        ders_acilislari = imlec.fetchall()

        # Ders başarı görünümü
        imlec.execute("""
            SELECT *
            FROM vw_dersbasari
        """)
        ders_basari = imlec.fetchall()

        # Bölüm öğrenci istatistikleri görünümü
        imlec.execute("""
            SELECT *
            FROM vw_bolumogrenciistatistik
        """)
        bolum_istatistikleri = imlec.fetchall()

        # Bölüm başarı raporu
        imlec.execute("""
            SELECT
                b.BolumAdi,
                d.DersKodu,
                d.DersAdi,
                COUNT(DISTINCT dk.DersKayitID) AS OgrenciSayisi,
                ROUND(AVG(n.Puan), 2) AS OrtalamaPuan
            FROM bolumler b
            INNER JOIN dersler d
                ON b.BolumID = d.BolumID
            INNER JOIN dersacilislari da
                ON d.DersID = da.DersID
            INNER JOIN donemler dn
                ON da.DonemID = dn.DonemID
            LEFT JOIN derskayitlari dk
                ON da.DersAcilisID = dk.DersAcilisID
                AND dk.KayitDurumu = 'Aktif'
            LEFT JOIN notlar n
                ON dk.DersKayitID = n.DersKayitID
            WHERE dn.AkademikYil = %s
              AND dn.DonemAdi = %s
            GROUP BY
                b.BolumAdi,
                d.DersKodu,
                d.DersAdi
        """, ("2026-2027", "Güz"))

        bolum_basari_raporu = imlec.fetchall()

        # Bölüm listesi
        imlec.execute("""
            SELECT
                BolumID,
                BolumAdi
            FROM bolumler
            ORDER BY BolumAdi
        """)
        bolumler = imlec.fetchall()

        # Profilsiz aktif öğrenci hesapları
        imlec.execute("""
            SELECT
                k.KullaniciID,
                k.KullaniciAdi,
                k.Eposta
            FROM kullanicilar k
            LEFT JOIN ogrenciler o
                ON k.KullaniciID = o.KullaniciID
            WHERE k.RolID = 1
              AND k.AktifMi = 1
              AND o.OgrenciID IS NULL
            ORDER BY k.KullaniciAdi
        """)
        profilsiz_ogrenciler = imlec.fetchall()

        # Profilsiz aktif akademisyen hesapları
        imlec.execute("""
            SELECT
                k.KullaniciID,
                k.KullaniciAdi,
                k.Eposta
            FROM kullanicilar k
            LEFT JOIN akademisyenler a
                ON k.KullaniciID = a.KullaniciID
            WHERE k.RolID = 2
              AND k.AktifMi = 1
              AND a.AkademisyenID IS NULL
            ORDER BY k.KullaniciAdi
        """)
        profilsiz_akademisyenler = imlec.fetchall()

        return render_template(
            "admin_dashboard.html",
            kullanicilar=kullanicilar,
            ogrenciler=ogrenciler,
            akademisyenler=akademisyenler,
            dersler=dersler,
            ders_acilislari=ders_acilislari,
            donemler=donemler,
            bolum_basari_raporu=bolum_basari_raporu,
            ders_basari=ders_basari,
            bolum_istatistikleri=bolum_istatistikleri,
            bolumler=bolumler,
            profilsiz_ogrenciler=profilsiz_ogrenciler,
            profilsiz_akademisyenler=profilsiz_akademisyenler,
            kullanici_sayisi=len(kullanicilar),
            ogrenci_sayisi=len(ogrenciler),
            akademisyen_sayisi=len(akademisyenler),
            ders_sayisi=len(dersler)
        )

    finally:
        imlec.close()
        baglanti.close()


@app.route("/admin/ogrenci-profili-ekle", methods=["POST"])
@rol_gerekli(["Admin"])
def ogrenci_profili_ekle():
    kullanici_id = request.form.get("kullanici_id", "")
    ogrenci_no = request.form.get("ogrenci_no", "").strip()
    bolum_id = request.form.get("bolum_id", "")
    kayit_tarihi = request.form.get("kayit_tarihi", "")
    sinif = request.form.get("sinif", "")
    gano = request.form.get("gano", "")

    if not all([kullanici_id, ogrenci_no, bolum_id,
                kayit_tarihi, sinif, gano]):
        return bildirim_goster(
            "Tüm öğrenci profili alanlarını doldurmalısınız.",
            "admin_paneli"
        )

    try:
        kullanici_id = int(kullanici_id)
        bolum_id = int(bolum_id)
        sinif = int(sinif)
        gano = float(gano)

        if sinif < 1 or sinif > 8 or not 0 <= gano <= 4:
            return bildirim_goster(
                "Sınıf 1-8 arasında, GANO ise 0-4 arasında olmalıdır.",
                "admin_paneli"
            )

    except (ValueError, TypeError):
        return bildirim_goster(
            "Öğrenci profili için girilen bilgiler geçersiz.",
            "admin_paneli"
        )

    baglanti = veritabani_baglantisi()

    if baglanti is None:
        return render_template(
            "login.html",
            hata="Veritabanına bağlanılamadı. Öğrenci profili oluşturulamadı."
        ), 500

    imlec = baglanti.cursor()

    try:
        imlec.execute("""
            SELECT KullaniciID
            FROM kullanicilar
            WHERE KullaniciID = %s
              AND RolID = 1
              AND AktifMi = 1
        """, (kullanici_id,))

        if imlec.fetchone() is None:
            return bildirim_goster(
                "Aktif öğrenci hesabı bulunamadı.",
                "admin_paneli"
            )

        imlec.execute("""
            INSERT INTO ogrenciler
            (KullaniciID, BolumID, OgrenciNo,
             KayitTarihi, Sinif, GANO)
            VALUES (%s, %s, %s, %s, %s, %s)
        """, (
            kullanici_id,
            bolum_id,
            ogrenci_no,
            kayit_tarihi,
            sinif,
            gano
        ))

        baglanti.commit()

        flash("Öğrenci profili başarıyla oluşturuldu.", "success")
        return redirect(url_for("admin_paneli"))

    except mysql.connector.IntegrityError:
        baglanti.rollback()
        return bildirim_goster(
            "Bu kullanıcıya zaten öğrenci profili tanımlanmış olabilir "
            "veya öğrenci numarası kullanılıyor.",
            "admin_paneli"
        )

    except mysql.connector.Error as hata:
        baglanti.rollback()
        app.logger.exception("Öğrenci profili oluşturma hatası:")

        return bildirim_goster(
            "Öğrenci profili oluşturulurken veritabanı hatası oluştu.",
            "admin_paneli"
        )

    finally:
        imlec.close()
        baglanti.close()

@app.route("/admin/akademisyen-profili-ekle", methods=["POST"])
@rol_gerekli(["Admin"])
def akademisyen_profili_ekle():
    kullanici_id = request.form.get("kullanici_id", "")
    sicil_no = request.form.get("sicil_no", "").strip()
    bolum_id = request.form.get("bolum_id", "")
    unvan = request.form.get("unvan", "").strip()
    ise_baslama_tarihi = request.form.get("ise_baslama_tarihi", "")

    if not all([kullanici_id, sicil_no, bolum_id, unvan]):
        return bildirim_goster(
            "Zorunlu akademisyen profili alanlarını doldurmalısınız.",
            "admin_paneli"
        )

    try:
        kullanici_id = int(kullanici_id)
        bolum_id = int(bolum_id)

        if len(sicil_no) > 20 or len(unvan) > 50:
            return bildirim_goster(
                "Sicil numarası en fazla 20, unvan en fazla 50 karakter olabilir.",
                "admin_paneli"
            )

    except (ValueError, TypeError):
        return bildirim_goster(
            "Akademisyen profili için geçersiz bilgi girdiniz.",
            "admin_paneli"
        )

    baglanti = veritabani_baglantisi()

    if baglanti is None:
        return render_template(
            "login.html",
            hata="Veritabanına bağlanılamadı. Akademisyen profili oluşturulamadı."
        ), 500

    imlec = baglanti.cursor()

    try:
        imlec.execute("""
            SELECT KullaniciID
            FROM kullanicilar
            WHERE KullaniciID = %s
              AND RolID = 2
              AND AktifMi = 1
        """, (kullanici_id,))

        if imlec.fetchone() is None:
            return bildirim_goster(
                "Aktif akademisyen hesabı bulunamadı.",
                "admin_paneli"
            )

        imlec.execute("""
            INSERT INTO akademisyenler
            (KullaniciID, BolumID, SicilNo, Unvan, IseBaslamaTarihi)
            VALUES (%s, %s, %s, %s, %s)
        """, (
            kullanici_id,
            bolum_id,
            sicil_no,
            unvan,
            ise_baslama_tarihi if ise_baslama_tarihi else None
        ))

        baglanti.commit()

        flash("Akademisyen profili başarıyla oluşturuldu.", "success")
        return redirect(url_for("admin_paneli"))

    except mysql.connector.IntegrityError:
        baglanti.rollback()
        return bildirim_goster(
            "Bu kullanıcıya zaten akademisyen profili tanımlanmış olabilir "
            "veya sicil numarası kullanılıyor.",
            "admin_paneli"
        )

    except mysql.connector.Error as hata:
        baglanti.rollback()
        app.logger.exception("Akademisyen profili oluşturma hatası:")

        return bildirim_goster(
            "Akademisyen profili oluşturulurken veritabanı hatası oluştu.",
            "admin_paneli"
        )

    finally:
        imlec.close()
        baglanti.close()

@app.route("/admin/kullanici-durum/<int:kullanici_id>", methods=["POST"])
@rol_gerekli(["Admin"])
def kullanici_durum_degistir(kullanici_id):
    if kullanici_id == session["kullanici_id"]:
        return bildirim_goster(
            "Kendi hesabınızın durumunu değiştiremezsiniz.",
            "admin_paneli"
        )

    baglanti = veritabani_baglantisi()

    if baglanti is None:
        return render_template(
            "login.html",
            hata="Veritabanına bağlanılamadı. Kullanıcı durumu değiştirilemedi."
        ), 500

    imlec = baglanti.cursor()

    try:
        imlec.execute("""
            UPDATE kullanicilar
            SET AktifMi = CASE
                WHEN AktifMi = 1 THEN 0
                ELSE 1
            END
            WHERE KullaniciID = %s
        """, (kullanici_id,))

        if imlec.rowcount == 0:
            baglanti.rollback()
            return bildirim_goster(
                "Durumu değiştirilecek kullanıcı bulunamadı.",
                "admin_paneli"
            )

        baglanti.commit()

        flash("Kullanıcı hesabının durumu başarıyla değiştirildi.", "success")
        return redirect(url_for("admin_paneli"))

    except mysql.connector.Error as hata:
        baglanti.rollback()
        app.logger.exception("Kullanıcı durumu güncelleme hatası:")

        return bildirim_goster(
            "Kullanıcı durumu güncellenemedi.",
            "admin_paneli"
        )

    finally:
        imlec.close()
        baglanti.close()
@app.route("/admin/kullanici-ekle", methods=["POST"])
@rol_gerekli(["Admin"])
def kullanici_ekle():
    kullanici_adi = request.form.get("kullanici_adi", "").strip()
    eposta = request.form.get("eposta", "").strip()
    sifre = request.form.get("sifre", "")
    rol_id = request.form.get("rol_id", "")

    if not kullanici_adi or not eposta or not sifre or not rol_id:
        return bildirim_goster(
            "Tüm kullanıcı alanlarını doldurmalısınız.",
            "admin_paneli"
        )

    if len(kullanici_adi) > 50 or len(eposta) > 100:
        return bildirim_goster(
            "Kullanıcı adı veya e-posta izin verilen uzunluğu aşıyor.",
            "admin_paneli"
        )

    if len(sifre) < 8:
        return bildirim_goster(
            "Şifre en az 8 karakter olmalıdır.",
            "admin_paneli"
        )

    if "@" not in eposta or "." not in eposta.split("@")[-1]:
        return bildirim_goster(
            "Geçerli bir e-posta adresi girin.",
            "admin_paneli"
        )

    try:
        rol_id = int(rol_id)

        if rol_id not in (1, 2, 3):
            return bildirim_goster(
                "Geçersiz rol seçimi.",
                "admin_paneli"
            )

    except ValueError:
        return bildirim_goster(
            "Geçersiz rol seçimi.",
            "admin_paneli"
        )

    sifre_hash = generate_password_hash(sifre)

    baglanti = veritabani_baglantisi()

    if baglanti is None:
        return render_template(
            "login.html",
            hata="Veritabanına bağlanılamadı. Kullanıcı oluşturulamadı."
        ), 500

    imlec = baglanti.cursor()

    try:
        imlec.execute("""
            INSERT INTO kullanicilar
            (RolID, KullaniciAdi, Eposta, SifreHash, AktifMi)
            VALUES (%s, %s, %s, %s, 1)
        """, (rol_id, kullanici_adi, eposta, sifre_hash))

        baglanti.commit()

        flash("Yeni kullanıcı başarıyla oluşturuldu.", "success")
        return redirect(url_for("admin_paneli"))

    except mysql.connector.IntegrityError:
        baglanti.rollback()
        return bildirim_goster(
            "Bu kullanıcı adı veya e-posta adresi zaten kullanılıyor.",
            "admin_paneli"
        )

    except mysql.connector.Error as hata:
        baglanti.rollback()
        app.logger.exception("Kullanıcı oluşturma hatası:")

        return bildirim_goster(
            "Kullanıcı oluşturulurken bir veritabanı hatası oluştu.",
            "admin_paneli"
        )

    finally:
        imlec.close()
        baglanti.close()

@app.route("/admin/ders-ekle", methods=["POST"])
@rol_gerekli(["Admin"])
def ders_ekle():
    bolum_id = request.form.get("bolum_id", "")
    ders_kodu = request.form.get("ders_kodu", "").strip()
    ders_adi = request.form.get("ders_adi", "").strip()
    akts = request.form.get("akts", "")
    teorik_saat = request.form.get("teorik_saat", "")
    uygulama_saat = request.form.get("uygulama_saat", "")
    aciklama = request.form.get("aciklama", "").strip()

    if not all([bolum_id, ders_kodu, ders_adi, akts,
                teorik_saat, uygulama_saat]):
        return bildirim_goster(
            "Zorunlu ders alanlarını doldurmalısınız.",
            "admin_paneli"
        )

    try:
        bolum_id = int(bolum_id)
        akts = int(akts)
        teorik_saat = int(teorik_saat)
        uygulama_saat = int(uygulama_saat)

        if akts <= 0 or teorik_saat < 0 or uygulama_saat < 0:
            return bildirim_goster(
                "AKTS pozitif olmalı, ders saatleri negatif olamaz.",
                "admin_paneli"
            )

        if (len(ders_kodu) > 20 or len(ders_adi) > 100
                or len(aciklama) > 200):
            return bildirim_goster(
                "Girilen ders bilgileri izin verilen uzunluğu aşıyor.",
                "admin_paneli"
            )

    except (ValueError, TypeError):
        return bildirim_goster(
            "Sayısal ders alanlarına geçerli değerler girin.",
            "admin_paneli"
        )

    baglanti = veritabani_baglantisi()

    if baglanti is None:
        return render_template(
            "login.html",
            hata="Veritabanına bağlanılamadı. Ders eklenemedi."
        ), 500

    imlec = baglanti.cursor()

    try:
        imlec.execute("""
            INSERT INTO dersler
            (BolumID, DersKodu, DersAdi, AKTS,
             TeorikSaat, UygulamaSaat, Aciklama)
            VALUES (%s, %s, %s, %s, %s, %s, %s)
        """, (
            bolum_id,
            ders_kodu,
            ders_adi,
            akts,
            teorik_saat,
            uygulama_saat,
            aciklama if aciklama else None
        ))

        baglanti.commit()

        flash("Ders başarıyla eklendi.", "success")
        return redirect(url_for("admin_paneli"))

    except mysql.connector.IntegrityError:
        baglanti.rollback()
        return bildirim_goster(
            "Ders kodu zaten kullanılıyor veya seçilen bölüm bulunamadı.",
            "admin_paneli"
        )

    except mysql.connector.Error as hata:
        baglanti.rollback()
        app.logger.exception("Ders ekleme hatası:")

        return bildirim_goster(
            "Ders eklenirken bir veritabanı hatası oluştu.",
            "admin_paneli"
        )

    finally:
        imlec.close()
        baglanti.close()

@app.route("/admin/ders-guncelle/<int:ders_id>", methods=["POST"])
@rol_gerekli(["Admin"])
def ders_guncelle(ders_id):
    ders_kodu = request.form.get("ders_kodu", "").strip()
    ders_adi = request.form.get("ders_adi", "").strip()
    bolum_id = request.form.get("bolum_id", "")
    akts = request.form.get("akts", "")
    teorik_saat = request.form.get("teorik_saat", "")
    uygulama_saat = request.form.get("uygulama_saat", "")
    aciklama = request.form.get("aciklama", "").strip()

    if not all([ders_kodu, ders_adi, bolum_id, akts,
                teorik_saat, uygulama_saat]):
        return bildirim_goster(
            "Zorunlu ders alanlarını doldurmalısınız.",
            "admin_paneli"
        )

    try:
        bolum_id = int(bolum_id)
        akts = int(akts)
        teorik_saat = int(teorik_saat)
        uygulama_saat = int(uygulama_saat)

        if akts <= 0 or teorik_saat < 0 or uygulama_saat < 0:
            return bildirim_goster(
                "AKTS pozitif olmalı, ders saatleri negatif olamaz.",
                "admin_paneli"
            )

        if (len(ders_kodu) > 20 or len(ders_adi) > 100
                or len(aciklama) > 200):
            return bildirim_goster(
                "Girilen ders bilgileri izin verilen uzunluğu aşıyor.",
                "admin_paneli"
            )

    except (ValueError, TypeError):
        return bildirim_goster(
            "Ders bilgilerini kontrol edin.",
            "admin_paneli"
        )

    baglanti = veritabani_baglantisi()

    if baglanti is None:
        return render_template(
            "login.html",
            hata="Veritabanına bağlanılamadı. Ders güncellenemedi."
        ), 500

    imlec = baglanti.cursor()

    try:
        imlec.execute(
            "SELECT DersID FROM dersler WHERE DersID = %s",
            (ders_id,)
        )

        if imlec.fetchone() is None:
            return bildirim_goster(
                "Güncellenecek ders bulunamadı.",
                "admin_paneli"
            )

        imlec.execute("""
            UPDATE dersler
            SET BolumID = %s,
                DersKodu = %s,
                DersAdi = %s,
                AKTS = %s,
                TeorikSaat = %s,
                UygulamaSaat = %s,
                Aciklama = %s
            WHERE DersID = %s
        """, (
            bolum_id,
            ders_kodu,
            ders_adi,
            akts,
            teorik_saat,
            uygulama_saat,
            aciklama if aciklama else None,
            ders_id
        ))

        baglanti.commit()

        flash("Ders bilgileri başarıyla güncellendi.", "success")
        return redirect(url_for("admin_paneli"))

    except mysql.connector.IntegrityError:
        baglanti.rollback()
        return bildirim_goster(
            "Ders kodu zaten kullanılıyor veya seçilen bölüm bulunamadı.",
            "admin_paneli"
        )

    except mysql.connector.Error as hata:
        baglanti.rollback()
        app.logger.exception("Ders güncelleme hatası:")

        return bildirim_goster(
            "Ders güncellenirken bir veritabanı hatası oluştu.",
            "admin_paneli"
        )

    finally:
        imlec.close()
        baglanti.close()

@app.route("/admin/ders-sil/<int:ders_id>", methods=["POST"])
@rol_gerekli(["Admin"])
def ders_sil(ders_id):
    baglanti = veritabani_baglantisi()

    if baglanti is None:
        return render_template(
            "login.html",
            hata="Veritabanına bağlanılamadı. Ders silinemedi."
        ), 500

    imlec = baglanti.cursor()

    try:
        # Dersin varlığını kontrol et
        imlec.execute("""
            SELECT DersID
            FROM dersler
            WHERE DersID = %s
        """, (ders_id,))

        if imlec.fetchone() is None:
            return bildirim_goster(
                "Silinmek istenen ders bulunamadı.",
                "admin_paneli"
            )

        # Derse ait açılmış ders var mı?
        imlec.execute("""
            SELECT COUNT(*)
            FROM dersacilislari
            WHERE DersID = %s
        """, (ders_id,))

        ders_acilis_sayisi = imlec.fetchone()[0]

        if ders_acilis_sayisi > 0:
            return bildirim_goster(
                "Bu dersin dönemlerde açılmış kayıtları bulunduğu için "
                "silinemez. Önce ilgili ders açılışlarını yönetmelisiniz.",
                "admin_paneli"
            )

        # Ders açılışı yoksa sil
        imlec.execute("""
            DELETE FROM dersler
            WHERE DersID = %s
        """, (ders_id,))

        baglanti.commit()

        flash("Ders başarıyla silindi.", "success")
        return redirect(url_for("admin_paneli"))

    except mysql.connector.Error as hata:
        baglanti.rollback()
        app.logger.exception("Ders silme hatası:")

        return bildirim_goster(
            "Ders silinemedi. Veritabanı işlemini kontrol edin.",
            "admin_paneli"
        )

    finally:
        imlec.close()
        baglanti.close()

@app.route("/admin/ders-acilisi-ekle", methods=["POST"])
@rol_gerekli(["Admin"])
def ders_acilisi_ekle():
    ders_id = request.form.get("ders_id", type=int)
    donem_id = request.form.get("donem_id", type=int)
    akademisyen_id = request.form.get("akademisyen_id", type=int)
    sube_kodu = request.form.get("sube_kodu", "").strip()
    kontenjan = request.form.get("kontenjan", type=int)

    if not all([
        ders_id,
        donem_id,
        akademisyen_id,
        sube_kodu,
        kontenjan
    ]):
        return bildirim_goster(
            "Lütfen bütün ders açılışı alanlarını doldurun.",
            "admin_paneli"
        )

    if kontenjan <= 0 or len(sube_kodu) > 10:
        return bildirim_goster(
            "Kontenjan pozitif olmalı ve şube kodu en fazla 10 karakter olmalıdır.",
            "admin_paneli"
        )

    baglanti = veritabani_baglantisi()

    if baglanti is None:
        return render_template(
            "login.html",
            hata="Veritabanına bağlanılamadı. Ders açılışı oluşturulamadı."
        ), 500

    imlec = baglanti.cursor()

    try:
        imlec.execute(
            "SELECT DersID FROM dersler WHERE DersID = %s",
            (ders_id,)
        )

        if imlec.fetchone() is None:
            return bildirim_goster(
                "Seçilen ders bulunamadı.",
                "admin_paneli"
            )

        imlec.execute(
            "SELECT DonemID FROM donemler WHERE DonemID = %s",
            (donem_id,)
        )

        if imlec.fetchone() is None:
            return bildirim_goster(
                "Seçilen dönem bulunamadı.",
                "admin_paneli"
            )

        imlec.execute(
            "SELECT AkademisyenID FROM akademisyenler WHERE AkademisyenID = %s",
            (akademisyen_id,)
        )

        if imlec.fetchone() is None:
            return bildirim_goster(
                "Seçilen akademisyen bulunamadı.",
                "admin_paneli"
            )

        imlec.execute("""
            INSERT INTO dersacilislari
            (DersID, DonemID, AkademisyenID, SubeKodu,
             Kontenjan, KayitliOgrenciSayisi)
            VALUES (%s, %s, %s, %s, %s, 0)
        """, (
            ders_id,
            donem_id,
            akademisyen_id,
            sube_kodu,
            kontenjan
        ))

        baglanti.commit()

        flash("Ders açılışı başarıyla oluşturuldu.", "success")
        return redirect(url_for("admin_paneli"))

    except mysql.connector.IntegrityError:
        baglanti.rollback()
        return bildirim_goster(
            "Bu ders açılışı zaten mevcut olabilir. Ders, dönem ve şube bilgilerini kontrol edin.",
            "admin_paneli"
        )

    except mysql.connector.Error as hata:
        baglanti.rollback()
        app.logger.exception("Ders açılışı ekleme hatası:")

        return bildirim_goster(
            "Ders açılışı oluşturulurken bir veritabanı hatası oluştu.",
            "admin_paneli"
        )

    finally:
        imlec.close()
        baglanti.close()

@app.route("/cikis", methods=["POST"])
def cikis():
    session.clear()
    return redirect(url_for("ana_sayfa"))


if __name__ == "__main__":
    app.run(host="0.0.0.0", port=5000, debug=False)
