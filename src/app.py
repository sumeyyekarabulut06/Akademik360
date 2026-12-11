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
app.logger.setLevel("INFO")

app.config["SESSION_COOKIE_HTTPONLY"] = True
app.config["SESSION_COOKIE_SAMESITE"] = "Lax"
app.config["SESSION_COOKIE_SECURE"] = False  # Yerel HTTP geliÅŸtirme ortamÄ±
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

    # Ã–ÄŸrenci veya akademisyen profilinin varlÄ±ÄŸÄ±nÄ± kontrol et
    if rol == "Ogrenci":
        tablo = "Ogrenciler"
    elif rol == "Akademisyen":
        tablo = "Akademisyenler"
    else:
        session.clear()
        return redirect(url_for("ana_sayfa"))

    baglanti = veritabani_baglantisi()

    if baglanti is None:
        return render_template(
        "login.html",
        hata="YÃ¶netici paneli yÃ¼klenemedi. VeritabanÄ±na baÄŸlanÄ±lamadÄ±."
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
            hata="YÃ¶netici paneli yÃ¼klenirken bir veritabanÄ± hatasÄ± oluÅŸtu."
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
            hata="E-posta ve ÅŸifre alanlarÄ± boÅŸ bÄ±rakÄ±lamaz."
        ), 400

    baglanti = veritabani_baglantisi()

    if baglanti is None:
        return render_template(
            "login.html",
            hata="VeritabanÄ±na baÄŸlanÄ±lamadÄ±. LÃ¼tfen tekrar deneyin."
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
            FROM Kullanicilar k
            INNER JOIN Roller r ON k.RolID = r.RolID
            WHERE k.Eposta = %s
        """, (eposta,))

        kullanici = imlec.fetchone()

        if kullanici is None:
            return render_template(
                "login.html",
                hata="E-posta veya ÅŸifre hatalÄ±. LÃ¼tfen bilgilerinizi kontrol edin."
            ), 401

        if kullanici["AktifMi"] != 1:
            return render_template(
                "login.html",
                hata="Bu hesap aktif deÄŸil. LÃ¼tfen yÃ¶neticiyle iletiÅŸime geÃ§in."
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
                hata="E-posta veya ÅŸifre hatalÄ±. LÃ¼tfen bilgilerinizi kontrol edin."
            ), 401

        if kullanici["RolAdi"] not in [
            "Ogrenci", "Akademisyen", "Admin"
        ]:
            return render_template(
                "login.html",
                hata="Bu kullanÄ±cÄ± iÃ§in geÃ§erli bir rol tanÄ±mlanmamÄ±ÅŸ."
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
        app.logger.exception("GiriÅŸ veritabanÄ± hatasÄ±:")
        return render_template(
            "login.html",
            hata="GiriÅŸ sÄ±rasÄ±nda bir sistem hatasÄ± oluÅŸtu. LÃ¼tfen tekrar deneyin."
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
            hata="VeritabanÄ±na baÄŸlanÄ±lamadÄ±. LÃ¼tfen daha sonra tekrar deneyin."
        ), 500

    imlec = baglanti.cursor(dictionary=True)

    try:
        # Ã–ÄŸrenci bilgileri
        imlec.execute("""
            SELECT
                o.OgrenciID,
                o.OgrenciNo,
                k.KullaniciAdi,
                o.Sinif,
                o.GANO,
                b.BolumAdi,
                f.FakulteAdi
            FROM Ogrenciler o
            INNER JOIN Kullanicilar k
                ON o.KullaniciID = k.KullaniciID
            INNER JOIN Bolumler b
                ON o.BolumID = b.BolumID
            INNER JOIN Fakulteler f
                ON b.FakulteID = f.FakulteID
            WHERE o.KullaniciID = %s
        """, (session["kullanici_id"],))

        ogrenci = imlec.fetchone()

        if ogrenci is None:
            return render_template(
                "login.html",
                hata="Bu hesaba ait Ã¶ÄŸrenci profili henÃ¼z oluÅŸturulmamÄ±ÅŸ. "
                     "LÃ¼tfen yÃ¶neticiden Ã¶ÄŸrenci profilinizi oluÅŸturmasÄ±nÄ± isteyin."
            ), 403

        # SÄ±nav notlarÄ±
        imlec.execute("""
            SELECT
                d.DersKodu,
                d.DersAdi,
                s.SinavAdi,
                s.SinavTuru,
                n.Puan
            FROM DersKayitlari dk
            INNER JOIN DersAcilislari da
                ON dk.DersAcilisID = da.DersAcilisID
            INNER JOIN Dersler d
                ON da.DersID = d.DersID
            INNER JOIN Notlar n
                ON dk.DersKayitID = n.DersKayitID
            INNER JOIN Sinavlar s
                ON n.SinavID = s.SinavID
            WHERE dk.OgrenciID = %s
            ORDER BY d.DersAdi, s.SinavTarihi
        """, (ogrenci["OgrenciID"],))

        notlar = imlec.fetchall()

        # DevamsÄ±zlÄ±k kayÄ±tlarÄ±
        imlec.execute("""
            SELECT
                d.DersKodu,
                d.DersAdi,
                dv.DevamsizGun,
                dv.DersSaati,
                dv.Durum,
                dv.Aciklama
            FROM DersKayitlari dk
            INNER JOIN Devamsizliklar dv
                ON dk.DersKayitID = dv.DersKayitID
            INNER JOIN DersAcilislari da
                ON dk.DersAcilisID = da.DersAcilisID
            INNER JOIN Dersler d
                ON da.DersID = d.DersID
            WHERE dk.OgrenciID = %s
            ORDER BY dv.DevamsizGun
        """, (ogrenci["OgrenciID"],))

        devamsizliklar = imlec.fetchall()

        # Akademik baÅŸarÄ± istatistikleri
        imlec.execute("""
            SELECT
                o.GANO,
                COUNT(DISTINCT dk.DersKayitID) AS DersSayisi,
                COUNT(DISTINCT n.NotID) AS SinavSayisi,
                ROUND(AVG(n.Puan), 2) AS SinavOrtalama
            FROM Ogrenciler o
            LEFT JOIN DersKayitlari dk
                ON o.OgrenciID = dk.OgrenciID
            LEFT JOIN Notlar n
                ON dk.DersKayitID = n.DersKayitID
            WHERE o.OgrenciID = %s
            GROUP BY o.OgrenciID, o.GANO
        """, (ogrenci["OgrenciID"],))

        basari = imlec.fetchone()

        # Aktif dÃ¶nemde kayÄ±t olunabilecek dersler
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
                    FROM DersKayitlari dk2
                    WHERE dk2.DersAcilisID = da.DersAcilisID
                      AND dk2.KayitDurumu = 'Aktif'
                ) AS KayitliOgrenciSayisi
            FROM DersAcilislari da
            INNER JOIN Dersler d
                ON da.DersID = d.DersID
            INNER JOIN Donemler dn
                ON da.DonemID = dn.DonemID
            INNER JOIN Akademisyenler a
                ON da.AkademisyenID = a.AkademisyenID
            INNER JOIN Kullanicilar k
                ON a.KullaniciID = k.KullaniciID
            WHERE dn.AktifMi = 1
              AND NOT EXISTS (
                    SELECT 1
                    FROM DersKayitlari dk3
                    INNER JOIN DersAcilislari da3
                        ON dk3.DersAcilisID = da3.DersAcilisID
                    WHERE dk3.OgrenciID = %s
                      AND da3.DersID = da.DersID
                      AND da3.DonemID = da.DonemID
                      AND dk3.KayitDurumu = 'Aktif'
              )
            ORDER BY d.DersKodu, da.SubeKodu
        """, (ogrenci["OgrenciID"],))

        acik_dersler = imlec.fetchall()

        # Ã–ÄŸrencinin aktif kayÄ±tlÄ± olduÄŸu dersler
        imlec.execute("""
            SELECT
                dk.DersKayitID,
                d.DersKodu,
                d.DersAdi,
                d.AKTS,
                dn.AkademikYil,
                dn.DonemAdi,
                da.SubeKodu
            FROM DersKayitlari dk
            INNER JOIN DersAcilislari da
                ON dk.DersAcilisID = da.DersAcilisID
            INNER JOIN Dersler d
                ON da.DersID = d.DersID
            INNER JOIN Donemler dn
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
        app.logger.exception("Ã–ÄŸrenci paneli veritabanÄ± hatasÄ±:")

        return render_template(
            "login.html",
            hata="Ã–ÄŸrenci paneli yÃ¼klenirken bir hata oluÅŸtu."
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
            hata="VeritabanÄ±na baÄŸlanÄ±lamadÄ±. Ders kaydÄ± gerÃ§ekleÅŸtirilemedi."
        ), 500

    imlec = baglanti.cursor(dictionary=True)

    try:
        # Ã–ÄŸrenci profilini bul ve iÅŸlemi sÄ±rala
        imlec.execute("""
            SELECT OgrenciID
            FROM Ogrenciler
            WHERE KullaniciID = %s
            FOR UPDATE
        """, (session["kullanici_id"],))

        ogrenci = imlec.fetchone()

        if ogrenci is None:
            baglanti.rollback()
            return bildirim_goster(
                "Ã–ÄŸrenci profiliniz bulunamadÄ±.",
                "ogrenci_paneli"
            )

        ogrenci_id = ogrenci["OgrenciID"]

        # Ders aÃ§Ä±lÄ±ÅŸ bilgileri
        imlec.execute("""
            SELECT
                da.DersAcilisID,
                da.DersID,
                da.DonemID,
                da.Kontenjan,
                dn.AktifMi
            FROM DersAcilislari da
            INNER JOIN Donemler dn
                ON da.DonemID = dn.DonemID
            WHERE da.DersAcilisID = %s
            FOR UPDATE
        """, (ders_acilis_id,))

        ders = imlec.fetchone()

        if ders is None or ders["AktifMi"] != 1:
            baglanti.rollback()
            return bildirim_goster(
                "Bu ders iÃ§in kayÄ±t yapÄ±lamaz.",
                "ogrenci_paneli"
            )

        # AynÄ± ÅŸubede mevcut kayÄ±t kontrolÃ¼
        imlec.execute("""
            SELECT DersKayitID, KayitDurumu
            FROM DersKayitlari
            WHERE OgrenciID = %s
              AND DersAcilisID = %s
            FOR UPDATE
        """, (ogrenci_id, ders_acilis_id))

        eski_kayit = imlec.fetchone()

        if eski_kayit and eski_kayit["KayitDurumu"] == "Aktif":
            baglanti.rollback()
            return bildirim_goster(
                "Bu derse zaten kayÄ±tlÄ±sÄ±nÄ±z.",
                "ogrenci_paneli"
            )

        # AynÄ± dersin baÅŸka ÅŸubesine kayÄ±t kontrolÃ¼
        imlec.execute("""
            SELECT dk.DersKayitID
            FROM DersKayitlari dk
            INNER JOIN DersAcilislari da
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
                "Bu dersin baÅŸka bir ÅŸubesine zaten kayÄ±tlÄ±sÄ±nÄ±z.",
                "ogrenci_paneli"
            )

        # Kontenjan kontrolÃ¼
        imlec.execute("""
            SELECT COUNT(*) AS KayitSayisi
            FROM DersKayitlari
            WHERE DersAcilisID = %s
              AND KayitDurumu = 'Aktif'
        """, (ders_acilis_id,))

        kayit_sayisi = imlec.fetchone()["KayitSayisi"]

        if kayit_sayisi >= ders["Kontenjan"]:
            baglanti.rollback()
            return bildirim_goster(
                "Dersin kontenjanÄ± dolmuÅŸtur.",
                "ogrenci_paneli"
            )

        # KayÄ±t oluÅŸtur veya eski kaydÄ± yeniden etkinleÅŸtir
        if eski_kayit:
            imlec.execute("""
                UPDATE DersKayitlari
                SET KayitDurumu = 'Aktif',
                    KayitTarihi = CURRENT_TIMESTAMP
                WHERE DersKayitID = %s
            """, (eski_kayit["DersKayitID"],))
        else:
            imlec.execute("""
                INSERT INTO DersKayitlari
                (OgrenciID, DersAcilisID, KayitDurumu)
                VALUES (%s, %s, 'Aktif')
            """, (ogrenci_id, ders_acilis_id))

        # KayÄ±tlÄ± Ã¶ÄŸrenci sayÄ±sÄ±nÄ± gÃ¼ncelle
        imlec.execute("""
            UPDATE DersAcilislari
            SET KayitliOgrenciSayisi = %s
            WHERE DersAcilisID = %s
        """, (kayit_sayisi + 1, ders_acilis_id))

        baglanti.commit()

        return bildirim_goster(
            "Ders kaydÄ±nÄ±z baÅŸarÄ±yla oluÅŸturuldu.",
            "ogrenci_paneli",
            "success"
        )

    except mysql.connector.Error as hata:
        baglanti.rollback()
        app.logger.exception("Ders kayÄ±t hatasÄ±:")

        return bildirim_goster(
            "Ders kaydÄ± sÄ±rasÄ±nda bir veritabanÄ± hatasÄ± oluÅŸtu.",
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
            hata="VeritabanÄ±na baÄŸlanÄ±lamadÄ±. Ders kaydÄ± iptal edilemedi."
        ), 500

    imlec = baglanti.cursor(dictionary=True)

    try:
        imlec.execute("""
            SELECT dk.DersKayitID, dk.DersAcilisID
            FROM DersKayitlari dk
            INNER JOIN Ogrenciler o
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
                "Ä°ptal edilecek aktif ders kaydÄ± bulunamadÄ±.",
                "ogrenci_paneli"
            )

        # KaydÄ± iptal et
        imlec.execute("""
            UPDATE DersKayitlari
            SET KayitDurumu = 'Iptal'
            WHERE DersKayitID = %s
        """, (ders_kayit_id,))

        # Kontenjan sayÄ±sÄ±nÄ± gÃ¼ncelle
        imlec.execute("""
            UPDATE DersAcilislari
            SET KayitliOgrenciSayisi = (
                SELECT COUNT(*)
                FROM DersKayitlari
                WHERE DersAcilisID = %s
                  AND KayitDurumu = 'Aktif'
            )
            WHERE DersAcilisID = %s
        """, (kayit["DersAcilisID"], kayit["DersAcilisID"]))

        baglanti.commit()

        return bildirim_goster(
            "Ders kaydÄ±nÄ±z baÅŸarÄ±yla iptal edildi.",
            "ogrenci_paneli",
            "success"
        )

    except mysql.connector.Error as hata:
        baglanti.rollback()
        app.logger.exception("Ders kaydÄ± iptal hatasÄ±:")

        return bildirim_goster(
            "Ders kaydÄ± iptal edilirken bir veritabanÄ± hatasÄ± oluÅŸtu.",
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
            hata="VeritabanÄ±na baÄŸlanÄ±lamadÄ±. LÃ¼tfen daha sonra tekrar deneyin."
        ), 500

    imlec = baglanti.cursor(dictionary=True)

    try:
        imlec.execute("""
            SELECT AkademisyenID
            FROM Akademisyenler
            WHERE KullaniciID = %s
        """, (session["kullanici_id"],))

        akademisyen_kaydi = imlec.fetchone()

        if akademisyen_kaydi is None:
            return render_template(
                "login.html",
                hata="Bu hesaba ait akademisyen profili bulunamadÄ±. "
                     "LÃ¼tfen yÃ¶neticiden akademisyen profilinizi oluÅŸturmasÄ±nÄ± isteyin."
            ), 403

        akademisyen_id = akademisyen_kaydi["AkademisyenID"]

        # SÄ±nav notu ekleme
        if request.method == "POST":
            try:
                ders_kayit_id = int(request.form.get("ders_kayit_id", ""))
                sinav_id = int(request.form.get("sinav_id", ""))
                puan = float(request.form.get("puan", ""))

                if not 0 <= puan <= 100:
                    return bildirim_goster(
                        "Not 0 ile 100 arasÄ±nda olmalÄ±dÄ±r.",
                        "akademisyen_paneli"
                    )

                imlec.execute("""
                    SELECT dk.DersKayitID
                    FROM DersKayitlari dk
                    INNER JOIN DersAcilislari da
                        ON dk.DersAcilisID = da.DersAcilisID
                    INNER JOIN Sinavlar s
                        ON da.DersAcilisID = s.DersAcilisID
                    WHERE dk.DersKayitID = %s
                      AND s.SinavID = %s
                      AND da.AkademisyenID = %s
                      AND dk.KayitDurumu = 'Aktif'
                """, (ders_kayit_id, sinav_id, akademisyen_id))

                uygun_kayit = imlec.fetchone()

                if uygun_kayit is None:
                    return bildirim_goster(
                        "Bu Ã¶ÄŸrenci ve sÄ±nav iÃ§in not giriÅŸi yetkiniz bulunmuyor.",
                        "akademisyen_paneli"
                    )

                imlec.execute("""
                    INSERT INTO Notlar (DersKayitID, SinavID, Puan, Aciklama)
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
    "SÄ±nav notu baÅŸarÄ±yla kaydedildi.",
    "akademisyen_paneli",
    "success"
)
            except (ValueError, TypeError):
                baglanti.rollback()
                return bildirim_goster(
                    "LÃ¼tfen geÃ§erli bir Ã¶ÄŸrenci, sÄ±nav ve puan girin.",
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
            FROM Akademisyenler a
            INNER JOIN Kullanicilar k
                ON a.KullaniciID = k.KullaniciID
            INNER JOIN Bolumler b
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
            FROM DersAcilislari da
            INNER JOIN Dersler d
                ON da.DersID = d.DersID
            INNER JOIN Donemler dn
                ON da.DonemID = dn.DonemID
            LEFT JOIN DersKayitlari dk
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

        # KayÄ±tlÄ± Ã¶ÄŸrenciler
        imlec.execute("""
            SELECT
                d.DersKodu,
                d.DersAdi,
                o.OgrenciNo,
                k.KullaniciAdi,
                o.Sinif,
                o.GANO
            FROM DersAcilislari da
            INNER JOIN Dersler d
                ON da.DersID = d.DersID
            INNER JOIN DersKayitlari dk
                ON da.DersAcilisID = dk.DersAcilisID
            INNER JOIN Ogrenciler o
                ON dk.OgrenciID = o.OgrenciID
            INNER JOIN Kullanicilar k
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

        # Not giriÅŸ formu iÃ§in Ã¶ÄŸrenci ve sÄ±nav seÃ§enekleri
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
            FROM DersAcilislari da
            INNER JOIN Dersler d
                ON da.DersID = d.DersID
            INNER JOIN DersKayitlari dk
                ON da.DersAcilisID = dk.DersAcilisID
            INNER JOIN Ogrenciler o
                ON dk.OgrenciID = o.OgrenciID
            INNER JOIN Kullanicilar k
                ON o.KullaniciID = k.KullaniciID
            INNER JOIN Sinavlar s
                ON da.DersAcilisID = s.DersAcilisID
            WHERE da.AkademisyenID = %s
              AND dk.KayitDurumu = 'Aktif'
            ORDER BY d.DersAdi, o.OgrenciNo
        """, (akademisyen_id,))

        not_giris_secenekleri = imlec.fetchall()

        # Mevcut sÄ±nav notlarÄ±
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
            FROM Notlar n
            INNER JOIN DersKayitlari dk
                ON n.DersKayitID = dk.DersKayitID
            INNER JOIN Ogrenciler o
                ON dk.OgrenciID = o.OgrenciID
            INNER JOIN Kullanicilar k
                ON o.KullaniciID = k.KullaniciID
            INNER JOIN Sinavlar s
                ON n.SinavID = s.SinavID
            INNER JOIN DersAcilislari da
                ON dk.DersAcilisID = da.DersAcilisID
            INNER JOIN Dersler d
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
            "TÃ¼m sÄ±nav alanlarÄ±nÄ± doldurmalÄ±sÄ±nÄ±z.",
            "admin_paneli"
        )

    try:
        ders_acilis_id = int(ders_acilis_id)
        etki_yuzdesi = float(etki_yuzdesi)

        if not 0 < etki_yuzdesi <= 100:
            return bildirim_goster(
                "SÄ±nav etki yÃ¼zdesi 0 ile 100 arasÄ±nda olmalÄ±dÄ±r.",
                "admin_paneli"
            )

        from datetime import datetime
        datetime.strptime(sinav_tarihi, "%Y-%m-%d")

    except (ValueError, TypeError):
        return bildirim_goster(
            "SÄ±nav bilgilerini kontrol edin.",
            "admin_paneli"
        )

    if sinav_turu not in ("Vize", "Final", "BÃ¼tÃ¼nleme", "Quiz"):
        return bildirim_goster(
            "GeÃ§ersiz sÄ±nav tÃ¼rÃ¼.",
            "admin_paneli"
        )

    if len(sinav_adi) > 50:
        return bildirim_goster(
            "SÄ±nav adÄ± en fazla 50 karakter olabilir.",
            "admin_paneli"
        )

    baglanti = veritabani_baglantisi()

    if baglanti is None:
        return render_template(
            "login.html",
            hata="VeritabanÄ±na baÄŸlanÄ±lamadÄ±. SÄ±nav oluÅŸturulamadÄ±."
        ), 500

    imlec = baglanti.cursor()

    try:
        imlec.execute("""
            SELECT DersAcilisID
            FROM DersAcilislari
            WHERE DersAcilisID = %s
        """, (ders_acilis_id,))

        if imlec.fetchone() is None:
            return bildirim_goster(
                "GeÃ§ersiz ders aÃ§Ä±lÄ±ÅŸÄ±. LÃ¼tfen tekrar kontrol edin.",
                "admin_paneli"
            )

        imlec.execute("""
            INSERT INTO Sinavlar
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

        flash("SÄ±nav baÅŸarÄ±yla oluÅŸturuldu.", "success")
        return redirect(url_for("admin_paneli"))

    except mysql.connector.Error as hata:
        baglanti.rollback()
        app.logger.exception("SÄ±nav oluÅŸturma hatasÄ±:")

        return bildirim_goster(
            "SÄ±nav oluÅŸturulurken bir veritabanÄ± hatasÄ± oluÅŸtu.",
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
        return "VeritabanÄ±na baÄŸlanÄ±lamadÄ±."

    imlec = baglanti.cursor(dictionary=True)

    try:
        # KullanÄ±cÄ± bilgileri
        imlec.execute("""
            SELECT
                KullaniciID,
                KullaniciAdi,
                Eposta,
                AktifMi,
                OlusturmaTarihi
            FROM Kullanicilar
            ORDER BY KullaniciID
        """)
        kullanicilar = imlec.fetchall()

        # Ã–ÄŸrenci bilgileri
        imlec.execute("""
            SELECT
                o.OgrenciNo,
                k.KullaniciAdi,
                b.BolumAdi,
                o.Sinif,
                o.GANO
            FROM Ogrenciler o
            INNER JOIN Kullanicilar k
                ON o.KullaniciID = k.KullaniciID
            INNER JOIN Bolumler b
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
            FROM Akademisyenler a
            INNER JOIN Kullanicilar k
                ON a.KullaniciID = k.KullaniciID
            INNER JOIN Bolumler b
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
            FROM Dersler
            ORDER BY DersKodu
        """)
        dersler = imlec.fetchall()

        # DÃ¶nem bilgileri
        imlec.execute("""
            SELECT
                DonemID,
                DonemAdi,
                AkademikYil,
                BaslangicTarihi,
                BitisTarihi,
                AktifMi
            FROM Donemler
            ORDER BY BaslangicTarihi DESC
        """)
        donemler = imlec.fetchall()

        # Ders aÃ§Ä±lÄ±ÅŸlarÄ±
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
            FROM DersAcilislari da
            INNER JOIN Dersler d
                ON da.DersID = d.DersID
            INNER JOIN Donemler dn
                ON da.DonemID = dn.DonemID
            INNER JOIN Akademisyenler a
                ON da.AkademisyenID = a.AkademisyenID
            INNER JOIN Kullanicilar k
                ON a.KullaniciID = k.KullaniciID
            ORDER BY dn.BaslangicTarihi DESC, d.DersKodu, da.SubeKodu
        """)
        ders_acilislari = imlec.fetchall()

        # Ders baÅŸarÄ± gÃ¶rÃ¼nÃ¼mÃ¼
        imlec.execute("""
            SELECT *
            FROM vw_DersBasari
        """)
        ders_basari = imlec.fetchall()

        # BÃ¶lÃ¼m Ã¶ÄŸrenci istatistikleri gÃ¶rÃ¼nÃ¼mÃ¼
        imlec.execute("""
            SELECT *
            FROM vw_BolumOgrenciIstatistik
        """)
        bolum_istatistikleri = imlec.fetchall()

        # BÃ¶lÃ¼m baÅŸarÄ± raporu
        imlec.execute("""
            SELECT
                b.BolumAdi,
                d.DersKodu,
                d.DersAdi,
                COUNT(DISTINCT dk.DersKayitID) AS OgrenciSayisi,
                ROUND(AVG(n.Puan), 2) AS OrtalamaPuan
            FROM Bolumler b
            INNER JOIN Dersler d
                ON b.BolumID = d.BolumID
            INNER JOIN DersAcilislari da
                ON d.DersID = da.DersID
            INNER JOIN Donemler dn
                ON da.DonemID = dn.DonemID
            LEFT JOIN DersKayitlari dk
                ON da.DersAcilisID = dk.DersAcilisID
                AND dk.KayitDurumu = 'Aktif'
            LEFT JOIN Notlar n
                ON dk.DersKayitID = n.DersKayitID
            WHERE dn.AkademikYil = %s
              AND dn.DonemAdi = %s
            GROUP BY
                b.BolumAdi,
                d.DersKodu,
                d.DersAdi
        """, ("2026-2027", "GÃ¼z"))

        bolum_basari_raporu = imlec.fetchall()

        # BÃ¶lÃ¼m listesi
        imlec.execute("""
            SELECT
                BolumID,
                BolumAdi
            FROM Bolumler
            ORDER BY BolumAdi
        """)
        bolumler = imlec.fetchall()

        # Profilsiz aktif Ã¶ÄŸrenci hesaplarÄ±
        imlec.execute("""
            SELECT
                k.KullaniciID,
                k.KullaniciAdi,
                k.Eposta
            FROM Kullanicilar k
            LEFT JOIN Ogrenciler o
                ON k.KullaniciID = o.KullaniciID
            WHERE k.RolID = 1
              AND k.AktifMi = 1
              AND o.OgrenciID IS NULL
            ORDER BY k.KullaniciAdi
        """)
        profilsiz_ogrenciler = imlec.fetchall()

        # Profilsiz aktif akademisyen hesaplarÄ±
        imlec.execute("""
            SELECT
                k.KullaniciID,
                k.KullaniciAdi,
                k.Eposta
            FROM Kullanicilar k
            LEFT JOIN Akademisyenler a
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
            "TÃ¼m Ã¶ÄŸrenci profili alanlarÄ±nÄ± doldurmalÄ±sÄ±nÄ±z.",
            "admin_paneli"
        )

    try:
        kullanici_id = int(kullanici_id)
        bolum_id = int(bolum_id)
        sinif = int(sinif)
        gano = float(gano)

        if sinif < 1 or sinif > 8 or not 0 <= gano <= 4:
            return bildirim_goster(
                "SÄ±nÄ±f 1-8 arasÄ±nda, GANO ise 0-4 arasÄ±nda olmalÄ±dÄ±r.",
                "admin_paneli"
            )

    except (ValueError, TypeError):
        return bildirim_goster(
            "Ã–ÄŸrenci profili iÃ§in girilen bilgiler geÃ§ersiz.",
            "admin_paneli"
        )

    baglanti = veritabani_baglantisi()

    if baglanti is None:
        return render_template(
            "login.html",
            hata="VeritabanÄ±na baÄŸlanÄ±lamadÄ±. Ã–ÄŸrenci profili oluÅŸturulamadÄ±."
        ), 500

    imlec = baglanti.cursor()

    try:
        imlec.execute("""
            SELECT KullaniciID
            FROM Kullanicilar
            WHERE KullaniciID = %s
              AND RolID = 1
              AND AktifMi = 1
        """, (kullanici_id,))

        if imlec.fetchone() is None:
            return bildirim_goster(
                "Aktif Ã¶ÄŸrenci hesabÄ± bulunamadÄ±.",
                "admin_paneli"
            )

        imlec.execute("""
            INSERT INTO Ogrenciler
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

        flash("Ã–ÄŸrenci profili baÅŸarÄ±yla oluÅŸturuldu.", "success")
        return redirect(url_for("admin_paneli"))

    except mysql.connector.IntegrityError:
        baglanti.rollback()
        return bildirim_goster(
            "Bu kullanÄ±cÄ±ya zaten Ã¶ÄŸrenci profili tanÄ±mlanmÄ±ÅŸ olabilir "
            "veya Ã¶ÄŸrenci numarasÄ± kullanÄ±lÄ±yor.",
            "admin_paneli"
        )

    except mysql.connector.Error as hata:
        baglanti.rollback()
        app.logger.exception("Ã–ÄŸrenci profili oluÅŸturma hatasÄ±:")

        return bildirim_goster(
            "Ã–ÄŸrenci profili oluÅŸturulurken veritabanÄ± hatasÄ± oluÅŸtu.",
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
            "Zorunlu akademisyen profili alanlarÄ±nÄ± doldurmalÄ±sÄ±nÄ±z.",
            "admin_paneli"
        )

    try:
        kullanici_id = int(kullanici_id)
        bolum_id = int(bolum_id)

        if len(sicil_no) > 20 or len(unvan) > 50:
            return bildirim_goster(
                "Sicil numarasÄ± en fazla 20, unvan en fazla 50 karakter olabilir.",
                "admin_paneli"
            )

    except (ValueError, TypeError):
        return bildirim_goster(
            "Akademisyen profili iÃ§in geÃ§ersiz bilgi girdiniz.",
            "admin_paneli"
        )

    baglanti = veritabani_baglantisi()

    if baglanti is None:
        return render_template(
            "login.html",
            hata="VeritabanÄ±na baÄŸlanÄ±lamadÄ±. Akademisyen profili oluÅŸturulamadÄ±."
        ), 500

    imlec = baglanti.cursor()

    try:
        imlec.execute("""
            SELECT KullaniciID
            FROM Kullanicilar
            WHERE KullaniciID = %s
              AND RolID = 2
              AND AktifMi = 1
        """, (kullanici_id,))

        if imlec.fetchone() is None:
            return bildirim_goster(
                "Aktif akademisyen hesabÄ± bulunamadÄ±.",
                "admin_paneli"
            )

        imlec.execute("""
            INSERT INTO Akademisyenler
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

        flash("Akademisyen profili baÅŸarÄ±yla oluÅŸturuldu.", "success")
        return redirect(url_for("admin_paneli"))

    except mysql.connector.IntegrityError:
        baglanti.rollback()
        return bildirim_goster(
            "Bu kullanÄ±cÄ±ya zaten akademisyen profili tanÄ±mlanmÄ±ÅŸ olabilir "
            "veya sicil numarasÄ± kullanÄ±lÄ±yor.",
            "admin_paneli"
        )

    except mysql.connector.Error as hata:
        baglanti.rollback()
        app.logger.exception("Akademisyen profili oluÅŸturma hatasÄ±:")

        return bildirim_goster(
            "Akademisyen profili oluÅŸturulurken veritabanÄ± hatasÄ± oluÅŸtu.",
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
            "Kendi hesabÄ±nÄ±zÄ±n durumunu deÄŸiÅŸtiremezsiniz.",
            "admin_paneli"
        )

    baglanti = veritabani_baglantisi()

    if baglanti is None:
        return render_template(
            "login.html",
            hata="VeritabanÄ±na baÄŸlanÄ±lamadÄ±. KullanÄ±cÄ± durumu deÄŸiÅŸtirilemedi."
        ), 500

    imlec = baglanti.cursor()

    try:
        imlec.execute("""
            UPDATE Kullanicilar
            SET AktifMi = CASE
                WHEN AktifMi = 1 THEN 0
                ELSE 1
            END
            WHERE KullaniciID = %s
        """, (kullanici_id,))

        if imlec.rowcount == 0:
            baglanti.rollback()
            return bildirim_goster(
                "Durumu deÄŸiÅŸtirilecek kullanÄ±cÄ± bulunamadÄ±.",
                "admin_paneli"
            )

        baglanti.commit()

        flash("KullanÄ±cÄ± hesabÄ±nÄ±n durumu baÅŸarÄ±yla deÄŸiÅŸtirildi.", "success")
        return redirect(url_for("admin_paneli"))

    except mysql.connector.Error as hata:
        baglanti.rollback()
        app.logger.exception("KullanÄ±cÄ± durumu gÃ¼ncelleme hatasÄ±:")

        return bildirim_goster(
            "KullanÄ±cÄ± durumu gÃ¼ncellenemedi.",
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
            "TÃ¼m kullanÄ±cÄ± alanlarÄ±nÄ± doldurmalÄ±sÄ±nÄ±z.",
            "admin_paneli"
        )

    if len(kullanici_adi) > 50 or len(eposta) > 100:
        return bildirim_goster(
            "KullanÄ±cÄ± adÄ± veya e-posta izin verilen uzunluÄŸu aÅŸÄ±yor.",
            "admin_paneli"
        )

    if len(sifre) < 8:
        return bildirim_goster(
            "Åifre en az 8 karakter olmalÄ±dÄ±r.",
            "admin_paneli"
        )

    if "@" not in eposta or "." not in eposta.split("@")[-1]:
        return bildirim_goster(
            "GeÃ§erli bir e-posta adresi girin.",
            "admin_paneli"
        )

    try:
        rol_id = int(rol_id)

        if rol_id not in (1, 2, 3):
            return bildirim_goster(
                "GeÃ§ersiz rol seÃ§imi.",
                "admin_paneli"
            )

    except ValueError:
        return bildirim_goster(
            "GeÃ§ersiz rol seÃ§imi.",
            "admin_paneli"
        )

    sifre_hash = generate_password_hash(sifre)

    baglanti = veritabani_baglantisi()

    if baglanti is None:
        return render_template(
            "login.html",
            hata="VeritabanÄ±na baÄŸlanÄ±lamadÄ±. KullanÄ±cÄ± oluÅŸturulamadÄ±."
        ), 500

    imlec = baglanti.cursor()

    try:
        imlec.execute("""
            INSERT INTO Kullanicilar
            (RolID, KullaniciAdi, Eposta, SifreHash, AktifMi)
            VALUES (%s, %s, %s, %s, 1)
        """, (rol_id, kullanici_adi, eposta, sifre_hash))

        baglanti.commit()

        flash("Yeni kullanÄ±cÄ± baÅŸarÄ±yla oluÅŸturuldu.", "success")
        return redirect(url_for("admin_paneli"))

    except mysql.connector.IntegrityError:
        baglanti.rollback()
        return bildirim_goster(
            "Bu kullanÄ±cÄ± adÄ± veya e-posta adresi zaten kullanÄ±lÄ±yor.",
            "admin_paneli"
        )

    except mysql.connector.Error as hata:
        baglanti.rollback()
        app.logger.exception("KullanÄ±cÄ± oluÅŸturma hatasÄ±:")

        return bildirim_goster(
            "KullanÄ±cÄ± oluÅŸturulurken bir veritabanÄ± hatasÄ± oluÅŸtu.",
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
            "Zorunlu ders alanlarÄ±nÄ± doldurmalÄ±sÄ±nÄ±z.",
            "admin_paneli"
        )

    try:
        bolum_id = int(bolum_id)
        akts = int(akts)
        teorik_saat = int(teorik_saat)
        uygulama_saat = int(uygulama_saat)

        if akts <= 0 or teorik_saat < 0 or uygulama_saat < 0:
            return bildirim_goster(
                "AKTS pozitif olmalÄ±, ders saatleri negatif olamaz.",
                "admin_paneli"
            )

        if (len(ders_kodu) > 20 or len(ders_adi) > 100
                or len(aciklama) > 200):
            return bildirim_goster(
                "Girilen ders bilgileri izin verilen uzunluÄŸu aÅŸÄ±yor.",
                "admin_paneli"
            )

    except (ValueError, TypeError):
        return bildirim_goster(
            "SayÄ±sal ders alanlarÄ±na geÃ§erli deÄŸerler girin.",
            "admin_paneli"
        )

    baglanti = veritabani_baglantisi()

    if baglanti is None:
        return render_template(
            "login.html",
            hata="VeritabanÄ±na baÄŸlanÄ±lamadÄ±. Ders eklenemedi."
        ), 500

    imlec = baglanti.cursor()

    try:
        imlec.execute("""
            INSERT INTO Dersler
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

        flash("Ders baÅŸarÄ±yla eklendi.", "success")
        return redirect(url_for("admin_paneli"))

    except mysql.connector.IntegrityError:
        baglanti.rollback()
        return bildirim_goster(
            "Ders kodu zaten kullanÄ±lÄ±yor veya seÃ§ilen bÃ¶lÃ¼m bulunamadÄ±.",
            "admin_paneli"
        )

    except mysql.connector.Error as hata:
        baglanti.rollback()
        app.logger.exception("Ders ekleme hatasÄ±:")

        return bildirim_goster(
            "Ders eklenirken bir veritabanÄ± hatasÄ± oluÅŸtu.",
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
            "Zorunlu ders alanlarÄ±nÄ± doldurmalÄ±sÄ±nÄ±z.",
            "admin_paneli"
        )

    try:
        bolum_id = int(bolum_id)
        akts = int(akts)
        teorik_saat = int(teorik_saat)
        uygulama_saat = int(uygulama_saat)

        if akts <= 0 or teorik_saat < 0 or uygulama_saat < 0:
            return bildirim_goster(
                "AKTS pozitif olmalÄ±, ders saatleri negatif olamaz.",
                "admin_paneli"
            )

        if (len(ders_kodu) > 20 or len(ders_adi) > 100
                or len(aciklama) > 200):
            return bildirim_goster(
                "Girilen ders bilgileri izin verilen uzunluÄŸu aÅŸÄ±yor.",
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
            hata="VeritabanÄ±na baÄŸlanÄ±lamadÄ±. Ders gÃ¼ncellenemedi."
        ), 500

    imlec = baglanti.cursor()

    try:
        imlec.execute(
            "SELECT DersID FROM Dersler WHERE DersID = %s",
            (ders_id,)
        )

        if imlec.fetchone() is None:
            return bildirim_goster(
                "GÃ¼ncellenecek ders bulunamadÄ±.",
                "admin_paneli"
            )

        imlec.execute("""
            UPDATE Dersler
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

        flash("Ders bilgileri baÅŸarÄ±yla gÃ¼ncellendi.", "success")
        return redirect(url_for("admin_paneli"))

    except mysql.connector.IntegrityError:
        baglanti.rollback()
        return bildirim_goster(
            "Ders kodu zaten kullanÄ±lÄ±yor veya seÃ§ilen bÃ¶lÃ¼m bulunamadÄ±.",
            "admin_paneli"
        )

    except mysql.connector.Error as hata:
        baglanti.rollback()
        app.logger.exception("Ders gÃ¼ncelleme hatasÄ±:")

        return bildirim_goster(
            "Ders gÃ¼ncellenirken bir veritabanÄ± hatasÄ± oluÅŸtu.",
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
            hata="VeritabanÄ±na baÄŸlanÄ±lamadÄ±. Ders silinemedi."
        ), 500

    imlec = baglanti.cursor()

    try:
        # Dersin varlÄ±ÄŸÄ±nÄ± kontrol et
        imlec.execute("""
            SELECT DersID
            FROM Dersler
            WHERE DersID = %s
        """, (ders_id,))

        if imlec.fetchone() is None:
            return bildirim_goster(
                "Silinmek istenen ders bulunamadÄ±.",
                "admin_paneli"
            )

        # Derse ait aÃ§Ä±lmÄ±ÅŸ ders var mÄ±?
        imlec.execute("""
            SELECT COUNT(*)
            FROM DersAcilislari
            WHERE DersID = %s
        """, (ders_id,))

        ders_acilis_sayisi = imlec.fetchone()[0]

        if ders_acilis_sayisi > 0:
            return bildirim_goster(
                "Bu dersin dÃ¶nemlerde aÃ§Ä±lmÄ±ÅŸ kayÄ±tlarÄ± bulunduÄŸu iÃ§in "
                "silinemez. Ã–nce ilgili ders aÃ§Ä±lÄ±ÅŸlarÄ±nÄ± yÃ¶netmelisiniz.",
                "admin_paneli"
            )

        # Ders aÃ§Ä±lÄ±ÅŸÄ± yoksa sil
        imlec.execute("""
            DELETE FROM Dersler
            WHERE DersID = %s
        """, (ders_id,))

        baglanti.commit()

        flash("Ders baÅŸarÄ±yla silindi.", "success")
        return redirect(url_for("admin_paneli"))

    except mysql.connector.Error as hata:
        baglanti.rollback()
        app.logger.exception("Ders silme hatasÄ±:")

        return bildirim_goster(
            "Ders silinemedi. VeritabanÄ± iÅŸlemini kontrol edin.",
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
            "LÃ¼tfen bÃ¼tÃ¼n ders aÃ§Ä±lÄ±ÅŸÄ± alanlarÄ±nÄ± doldurun.",
            "admin_paneli"
        )

    if kontenjan <= 0 or len(sube_kodu) > 10:
        return bildirim_goster(
            "Kontenjan pozitif olmalÄ± ve ÅŸube kodu en fazla 10 karakter olmalÄ±dÄ±r.",
            "admin_paneli"
        )

    baglanti = veritabani_baglantisi()

    if baglanti is None:
        return render_template(
            "login.html",
            hata="VeritabanÄ±na baÄŸlanÄ±lamadÄ±. Ders aÃ§Ä±lÄ±ÅŸÄ± oluÅŸturulamadÄ±."
        ), 500

    imlec = baglanti.cursor()

    try:
        imlec.execute(
            "SELECT DersID FROM Dersler WHERE DersID = %s",
            (ders_id,)
        )

        if imlec.fetchone() is None:
            return bildirim_goster(
                "SeÃ§ilen ders bulunamadÄ±.",
                "admin_paneli"
            )

        imlec.execute(
            "SELECT DonemID FROM Donemler WHERE DonemID = %s",
            (donem_id,)
        )

        if imlec.fetchone() is None:
            return bildirim_goster(
                "SeÃ§ilen dÃ¶nem bulunamadÄ±.",
                "admin_paneli"
            )

        imlec.execute(
            "SELECT AkademisyenID FROM Akademisyenler WHERE AkademisyenID = %s",
            (akademisyen_id,)
        )

        if imlec.fetchone() is None:
            return bildirim_goster(
                "SeÃ§ilen akademisyen bulunamadÄ±.",
                "admin_paneli"
            )

        imlec.execute("""
            INSERT INTO DersAcilislari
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

        flash("Ders aÃ§Ä±lÄ±ÅŸÄ± baÅŸarÄ±yla oluÅŸturuldu.", "success")
        return redirect(url_for("admin_paneli"))

    except mysql.connector.IntegrityError:
        baglanti.rollback()
        return bildirim_goster(
            "Bu ders aÃ§Ä±lÄ±ÅŸÄ± zaten mevcut olabilir. Ders, dÃ¶nem ve ÅŸube bilgilerini kontrol edin.",
            "admin_paneli"
        )

    except mysql.connector.Error as hata:
        baglanti.rollback()
        app.logger.exception("Ders aÃ§Ä±lÄ±ÅŸÄ± ekleme hatasÄ±:")

        return bildirim_goster(
            "Ders aÃ§Ä±lÄ±ÅŸÄ± oluÅŸturulurken bir veritabanÄ± hatasÄ± oluÅŸtu.",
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
