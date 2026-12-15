import re

import pytest

from src import app as app_module


class SahteImlec:
    def __init__(self, veritabani):
        self.veritabani = veritabani
        self.sonuc = None

    def execute(self, sorgu, parametreler=None):
        sorgu_duz = re.sub(r"\s+", " ", sorgu).strip().lower()
        self.veritabani.sorgular.append((sorgu_duz, parametreler))
        self.sonuc = None

        if "from ogrenciler" in sorgu_duz:
            self.sonuc = {"OgrenciID": 10}
        elif "from akademisyenler" in sorgu_duz:
            self.sonuc = {"AkademisyenID": 20}
        elif "from dersacilislari da" in sorgu_duz:
            self.sonuc = {
                "DersAcilisID": 30,
                "DersID": 40,
                "DonemID": 50,
                "Kontenjan": self.veritabani.kontenjan,
                "AktifMi": 1,
            }
        elif "select derskayitid, kayitdurumu" in sorgu_duz:
            self.sonuc = self.veritabani.eski_kayit
        elif "select dk.derskayitid" in sorgu_duz:
            if "inner join sinavlar" in sorgu_duz:
                self.sonuc = self.veritabani.uygun_kayit
            else:
                self.sonuc = self.veritabani.ayni_ders_kaydi
        elif "select count(*) as kayitsayisi" in sorgu_duz:
            self.sonuc = {"KayitSayisi": self.veritabani.kayit_sayisi}

        if sorgu_duz.startswith(("insert", "update", "delete")):
            self.veritabani.yazmalar.append((sorgu_duz, parametreler))

    def fetchone(self):
        return self.sonuc

    def close(self):
        pass


class SahteBaglanti:
    def __init__(
        self,
        kontenjan=5,
        kayit_sayisi=2,
        eski_kayit=None,
        ayni_ders_kaydi=None,
        uygun_kayit=None,
    ):
        self.kontenjan = kontenjan
        self.kayit_sayisi = kayit_sayisi
        self.eski_kayit = eski_kayit
        self.ayni_ders_kaydi = ayni_ders_kaydi
        self.uygun_kayit = uygun_kayit
        self.sorgular = []
        self.yazmalar = []
        self.commit_sayisi = 0
        self.rollback_sayisi = 0
        self.kapatildi = False

    def cursor(self, dictionary=False):
        assert dictionary is True
        return SahteImlec(self)

    def commit(self):
        self.commit_sayisi += 1

    def rollback(self):
        self.rollback_sayisi += 1

    def close(self):
        self.kapatildi = True


@pytest.fixture
def istemci(monkeypatch):
    monkeypatch.setitem(app_module.app.config, "TESTING", True)
    monkeypatch.setitem(app_module.app.config, "WTF_CSRF_ENABLED", False)
    monkeypatch.setitem(app_module.app.config, "SECRET_KEY", "test-secret-key")
    return app_module.app.test_client()

def sahte_baglantiyi_kur(monkeypatch, baglanti):
    cagri_sayisi = 0

    def sahte_veritabani_baglantisi():
        nonlocal cagri_sayisi
        cagri_sayisi += 1
        return baglanti

    monkeypatch.setattr(
        app_module, "veritabani_baglantisi", sahte_veritabani_baglantisi
    )
    return lambda: cagri_sayisi


def oturum_ac(istemci, kullanici_id, rol):
    with istemci.session_transaction() as oturum:
        oturum["kullanici_id"] = kullanici_id
        oturum["rol"] = rol


def test_basariyla_ders_kaydi_yapilir(istemci, monkeypatch):
    baglanti = SahteBaglanti()
    sahte_baglantiyi_kur(monkeypatch, baglanti)
    oturum_ac(istemci, 1, "Ogrenci")

    yanit = istemci.post("/ogrenci/ders-kaydi/30")

    assert yanit.status_code == 302
    assert len(baglanti.yazmalar) == 2
    assert "insert into derskayitlari" in baglanti.yazmalar[0][0]
    assert "update dersacilislari" in baglanti.yazmalar[1][0]
    assert baglanti.commit_sayisi == 1
    assert baglanti.rollback_sayisi == 0
    assert baglanti.kapatildi


def test_ayni_derse_tekrar_kayit_yazma_yapmadan_geri_alinir(
    istemci, monkeypatch
):
    baglanti = SahteBaglanti(
        eski_kayit={"DersKayitID": 99, "KayitDurumu": "Aktif"}
    )
    sahte_baglantiyi_kur(monkeypatch, baglanti)
    oturum_ac(istemci, 1, "Ogrenci")

    yanit = istemci.post("/ogrenci/ders-kaydi/30")

    assert yanit.status_code == 302
    assert baglanti.yazmalar == []
    assert baglanti.commit_sayisi == 0
    assert baglanti.rollback_sayisi == 1
    assert baglanti.kapatildi


def test_baska_subeye_kayit_yazma_yapmadan_geri_alinir(
    istemci, monkeypatch
):
    baglanti = SahteBaglanti(
        ayni_ders_kaydi={"DersKayitID": 88}
    )
    sahte_baglantiyi_kur(monkeypatch, baglanti)
    oturum_ac(istemci, 1, "Ogrenci")

    yanit = istemci.post("/ogrenci/ders-kaydi/30")

    assert yanit.status_code == 302
    assert baglanti.yazmalar == []
    assert baglanti.commit_sayisi == 0
    assert baglanti.rollback_sayisi == 1
    assert baglanti.kapatildi


def test_iptal_edilmis_ders_kaydi_yeniden_etkinlestirilir(
    istemci, monkeypatch
):
    baglanti = SahteBaglanti(
        eski_kayit={"DersKayitID": 99, "KayitDurumu": "Iptal"}
    )
    sahte_baglantiyi_kur(monkeypatch, baglanti)
    oturum_ac(istemci, 1, "Ogrenci")

    yanit = istemci.post("/ogrenci/ders-kaydi/30")

    ders_kaydi_yazmalari = [
        sorgu for sorgu, _ in baglanti.yazmalar
        if "derskayitlari" in sorgu
    ]
    assert yanit.status_code == 302
    assert len(ders_kaydi_yazmalari) == 1
    assert ders_kaydi_yazmalari[0].startswith("update derskayitlari")
    assert baglanti.commit_sayisi == 1
    assert baglanti.rollback_sayisi == 0
    assert baglanti.kapatildi


def test_kontenjan_doluyken_kayit_yapilmaz(istemci, monkeypatch):
    baglanti = SahteBaglanti(kontenjan=2, kayit_sayisi=2)
    sahte_baglantiyi_kur(monkeypatch, baglanti)
    oturum_ac(istemci, 1, "Ogrenci")

    yanit = istemci.post("/ogrenci/ders-kaydi/30")

    assert yanit.status_code == 302
    assert baglanti.yazmalar == []
    assert baglanti.commit_sayisi == 0
    assert baglanti.rollback_sayisi == 1
    assert baglanti.kapatildi


def test_gecerli_not_veritabanina_yazilir_ve_commit_edilir(
    istemci, monkeypatch
):
    baglanti = SahteBaglanti(uygun_kayit={"DersKayitID": 99})
    sahte_baglantiyi_kur(monkeypatch, baglanti)
    oturum_ac(istemci, 2, "Akademisyen")

    yanit = istemci.post(
        "/akademisyen",
        data={"ders_kayit_id": "99", "sinav_id": "8", "puan": "85"},
    )

    not_yazmalari = [
        parametreler
        for sorgu, parametreler in baglanti.yazmalar
        if "insert into notlar" in sorgu
    ]
    assert yanit.status_code == 302
    assert len(not_yazmalari) == 1
    assert not_yazmalari[0][2] == 85.0
    assert baglanti.commit_sayisi == 1
    assert baglanti.rollback_sayisi == 0
    assert baglanti.kapatildi


@pytest.mark.parametrize("puan", ["0", "100"])
def test_sinir_notlar_kabul_edilir(istemci, monkeypatch, puan):
    baglanti = SahteBaglanti(uygun_kayit={"DersKayitID": 99})
    sahte_baglantiyi_kur(monkeypatch, baglanti)
    oturum_ac(istemci, 2, "Akademisyen")

    yanit = istemci.post(
        "/akademisyen",
        data={"ders_kayit_id": "99", "sinav_id": "8", "puan": puan},
    )

    not_yazmalari = [
        parametreler
        for sorgu, parametreler in baglanti.yazmalar
        if "insert into notlar" in sorgu
    ]
    assert yanit.status_code == 302
    assert len(not_yazmalari) == 1
    assert not_yazmalari[0][2] == float(puan)
    assert baglanti.commit_sayisi == 1
    assert baglanti.rollback_sayisi == 0
    assert baglanti.kapatildi


@pytest.mark.parametrize("puan", ["-0.01", "100.01"])
def test_0_100_araligi_disindaki_not_veritabanina_yazilmaz(
    istemci, monkeypatch, puan
):
    baglanti = SahteBaglanti()
    sahte_baglantiyi_kur(monkeypatch, baglanti)
    oturum_ac(istemci, 2, "Akademisyen")

    yanit = istemci.post(
        "/akademisyen",
        data={"ders_kayit_id": "99", "sinav_id": "8", "puan": puan},
    )

    assert yanit.status_code == 302
    assert baglanti.yazmalar == []
    assert baglanti.commit_sayisi == 0
    assert baglanti.rollback_sayisi == 0
    assert baglanti.kapatildi
    assert all(
        "derskayitlari" not in sorgu and "notlar" not in sorgu
        for sorgu, _ in baglanti.sorgular
    )


def test_yetkisiz_kullanici_ders_kaydi_yapamaz(istemci, monkeypatch):
    baglanti = SahteBaglanti()
    baglanti_cagri_sayisi = sahte_baglantiyi_kur(monkeypatch, baglanti)
    oturum_ac(istemci, 3, "Admin")

    yanit = istemci.post("/ogrenci/ders-kaydi/30")

    assert yanit.status_code == 403
    assert baglanti_cagri_sayisi() == 0
    assert baglanti.yazmalar == []
    assert baglanti.commit_sayisi == 0
    assert baglanti.rollback_sayisi == 0
    assert not baglanti.kapatildi
