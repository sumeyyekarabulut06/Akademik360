CREATE DATABASE  IF NOT EXISTS `akademik360` /*!40100 DEFAULT CHARACTER SET utf8mb4 COLLATE utf8mb4_turkish_ci */ /*!80016 DEFAULT ENCRYPTION='N' */;
USE `akademik360`;
-- MySQL dump 10.13  Distrib 8.0.46, for Win64 (x86_64)
--
-- Host: localhost    Database: akademik360
-- ------------------------------------------------------
-- Server version	8.0.46

/*!40101 SET @OLD_CHARACTER_SET_CLIENT=@@CHARACTER_SET_CLIENT */;
/*!40101 SET @OLD_CHARACTER_SET_RESULTS=@@CHARACTER_SET_RESULTS */;
/*!40101 SET @OLD_COLLATION_CONNECTION=@@COLLATION_CONNECTION */;
/*!50503 SET NAMES utf8 */;
/*!40103 SET @OLD_TIME_ZONE=@@TIME_ZONE */;
/*!40103 SET TIME_ZONE='+00:00' */;
/*!40014 SET @OLD_UNIQUE_CHECKS=@@UNIQUE_CHECKS, UNIQUE_CHECKS=0 */;
/*!40014 SET @OLD_FOREIGN_KEY_CHECKS=@@FOREIGN_KEY_CHECKS, FOREIGN_KEY_CHECKS=0 */;
/*!40101 SET @OLD_SQL_MODE=@@SQL_MODE, SQL_MODE='NO_AUTO_VALUE_ON_ZERO' */;
/*!40111 SET @OLD_SQL_NOTES=@@SQL_NOTES, SQL_NOTES=0 */;

--
-- Table structure for table `akademisyenler`
--

DROP TABLE IF EXISTS `akademisyenler`;
/*!40101 SET @saved_cs_client     = @@character_set_client */;
/*!50503 SET character_set_client = utf8mb4 */;
CREATE TABLE `akademisyenler` (
  `AkademisyenID` int NOT NULL AUTO_INCREMENT,
  `KullaniciID` int NOT NULL,
  `BolumID` int NOT NULL,
  `SicilNo` varchar(20) COLLATE utf8mb4_turkish_ci NOT NULL,
  `Unvan` varchar(50) COLLATE utf8mb4_turkish_ci NOT NULL,
  `IseBaslamaTarihi` date DEFAULT NULL,
  PRIMARY KEY (`AkademisyenID`),
  UNIQUE KEY `KullaniciID_UNIQUE` (`KullaniciID`),
  UNIQUE KEY `SİcilNo_UNIQUE` (`SicilNo`),
  KEY `fk_akademisyenler_bolumler` (`BolumID`),
  CONSTRAINT `fk_akademisyenler_bolumler` FOREIGN KEY (`BolumID`) REFERENCES `bolumler` (`BolumID`),
  CONSTRAINT `fk_akademisyenler_kullanicilar` FOREIGN KEY (`KullaniciID`) REFERENCES `kullanicilar` (`KullaniciID`)
) ENGINE=InnoDB AUTO_INCREMENT=4 DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_turkish_ci;
/*!40101 SET character_set_client = @saved_cs_client */;

--
-- Table structure for table `bolumler`
--

DROP TABLE IF EXISTS `bolumler`;
/*!40101 SET @saved_cs_client     = @@character_set_client */;
/*!50503 SET character_set_client = utf8mb4 */;
CREATE TABLE `bolumler` (
  `BolumID` int NOT NULL AUTO_INCREMENT,
  `FakulteID` int NOT NULL,
  `BolumAdi` varchar(100) COLLATE utf8mb4_turkish_ci NOT NULL,
  `Aciklama` varchar(200) COLLATE utf8mb4_turkish_ci DEFAULT NULL,
  PRIMARY KEY (`BolumID`),
  KEY `fk_bolumler_fakulteler_idx` (`FakulteID`),
  CONSTRAINT `fk_bolumler_fakulteler` FOREIGN KEY (`FakulteID`) REFERENCES `fakulteler` (`FakulteID`)
) ENGINE=InnoDB AUTO_INCREMENT=2 DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_turkish_ci;
/*!40101 SET character_set_client = @saved_cs_client */;

--
-- Table structure for table `dersacilislari`
--

DROP TABLE IF EXISTS `dersacilislari`;
/*!40101 SET @saved_cs_client     = @@character_set_client */;
/*!50503 SET character_set_client = utf8mb4 */;
CREATE TABLE `dersacilislari` (
  `DersAcilisID` int NOT NULL AUTO_INCREMENT,
  `DersID` int NOT NULL,
  `DonemID` int NOT NULL,
  `AkademisyenID` int NOT NULL,
  `SubeKodu` varchar(10) COLLATE utf8mb4_turkish_ci NOT NULL,
  `Kontenjan` smallint NOT NULL,
  `KayitliOgrenciSayisi` smallint NOT NULL DEFAULT '0',
  PRIMARY KEY (`DersAcilisID`),
  UNIQUE KEY `uq_ders_donem_sube` (`DersID`,`DonemID`,`SubeKodu`),
  KEY `fk_dersacilislari_dersler_idx` (`DersID`),
  KEY `fk_dersacilislari_donemler_idx` (`DonemID`),
  KEY `fk_dersacilislari_akademisyenler_idx` (`AkademisyenID`),
  CONSTRAINT `fk_dersacilislari_akademisyenler` FOREIGN KEY (`AkademisyenID`) REFERENCES `akademisyenler` (`AkademisyenID`),
  CONSTRAINT `fk_dersacilislari_dersler` FOREIGN KEY (`DersID`) REFERENCES `dersler` (`DersID`),
  CONSTRAINT `fk_dersacilislari_donemler` FOREIGN KEY (`DonemID`) REFERENCES `donemler` (`DonemID`),
  CONSTRAINT `chk_ders_kayitli_sayi` CHECK (((`KayitliOgrenciSayisi` >= 0) and (`KayitliOgrenciSayisi` <= `Kontenjan`))),
  CONSTRAINT `chk_ders_kontenjan` CHECK ((`Kontenjan` > 0))
) ENGINE=InnoDB AUTO_INCREMENT=7 DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_turkish_ci;
/*!40101 SET character_set_client = @saved_cs_client */;

--
-- Table structure for table `derskayitlari`
--

DROP TABLE IF EXISTS `derskayitlari`;
/*!40101 SET @saved_cs_client     = @@character_set_client */;
/*!50503 SET character_set_client = utf8mb4 */;
CREATE TABLE `derskayitlari` (
  `DersKayitID` int NOT NULL AUTO_INCREMENT,
  `OgrenciID` int NOT NULL,
  `DersAcilisID` int NOT NULL,
  `KayitTarihi` datetime NOT NULL DEFAULT CURRENT_TIMESTAMP,
  `KayitDurumu` varchar(20) COLLATE utf8mb4_turkish_ci NOT NULL DEFAULT 'Aktif',
  PRIMARY KEY (`DersKayitID`),
  UNIQUE KEY `uq_ogrenci_dersacilis` (`OgrenciID`,`DersAcilisID`),
  KEY `fk_derskayitlari_dersacilislari_idx` (`DersAcilisID`),
  CONSTRAINT `fk_derskayitlari_dersacilislari` FOREIGN KEY (`DersAcilisID`) REFERENCES `dersacilislari` (`DersAcilisID`),
  CONSTRAINT `fk_derskayitlari_ogrenciler` FOREIGN KEY (`OgrenciID`) REFERENCES `ogrenciler` (`OgrenciID`)
) ENGINE=InnoDB AUTO_INCREMENT=11 DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_turkish_ci;
/*!40101 SET character_set_client = @saved_cs_client */;
/*!50003 SET @saved_cs_client      = @@character_set_client */ ;
/*!50003 SET @saved_cs_results     = @@character_set_results */ ;
/*!50003 SET @saved_col_connection = @@collation_connection */ ;
/*!50003 SET character_set_client  = utf8mb4 */ ;
/*!50003 SET character_set_results = utf8mb4 */ ;
/*!50003 SET collation_connection  = utf8mb4_0900_ai_ci */ ;
/*!50003 SET @saved_sql_mode       = @@sql_mode */ ;
/*!50003 SET sql_mode              = 'ONLY_FULL_GROUP_BY,STRICT_TRANS_TABLES,NO_ZERO_IN_DATE,NO_ZERO_DATE,ERROR_FOR_DIVISION_BY_ZERO,NO_ENGINE_SUBSTITUTION' */ ;
DELIMITER ;;
/*!50003 CREATE*/ /*!50017 */ /*!50003 TRIGGER `trg_ders_kaydi_sube_kontrol` BEFORE INSERT ON `derskayitlari` FOR EACH ROW BEGIN
    DECLARE v_sayac INT DEFAULT 0;

    IF NEW.KayitDurumu = 'Aktif' THEN

        SELECT COUNT(*)
        INTO v_sayac
        FROM DersKayitlari dk
        INNER JOIN DersAcilislari da_eski
            ON dk.DersAcilisID = da_eski.DersAcilisID
        INNER JOIN DersAcilislari da_yeni
            ON da_yeni.DersAcilisID = NEW.DersAcilisID
        WHERE dk.OgrenciID = NEW.OgrenciID
          AND da_eski.DersID = da_yeni.DersID
          AND da_eski.DonemID = da_yeni.DonemID
          AND dk.KayitDurumu = 'Aktif';

        IF v_sayac > 0 THEN
            SIGNAL SQLSTATE '45000'
            SET MESSAGE_TEXT =
                'Ogrenci ayni dersin baska bir subesine zaten kayitli.';
        END IF;

    END IF;
END */;;
DELIMITER ;
/*!50003 SET sql_mode              = @saved_sql_mode */ ;
/*!50003 SET character_set_client  = @saved_cs_client */ ;
/*!50003 SET character_set_results = @saved_cs_results */ ;
/*!50003 SET collation_connection  = @saved_col_connection */ ;
/*!50003 SET @saved_cs_client      = @@character_set_client */ ;
/*!50003 SET @saved_cs_results     = @@character_set_results */ ;
/*!50003 SET @saved_col_connection = @@collation_connection */ ;
/*!50003 SET character_set_client  = utf8mb4 */ ;
/*!50003 SET character_set_results = utf8mb4 */ ;
/*!50003 SET collation_connection  = utf8mb4_0900_ai_ci */ ;
/*!50003 SET @saved_sql_mode       = @@sql_mode */ ;
/*!50003 SET sql_mode              = 'ONLY_FULL_GROUP_BY,STRICT_TRANS_TABLES,NO_ZERO_IN_DATE,NO_ZERO_DATE,ERROR_FOR_DIVISION_BY_ZERO,NO_ENGINE_SUBSTITUTION' */ ;
DELIMITER ;;
/*!50003 CREATE*/ /*!50017 */ /*!50003 TRIGGER `trg_ders_kaydi_sube_guncelleme` BEFORE UPDATE ON `derskayitlari` FOR EACH ROW BEGIN
    DECLARE v_sayac INT DEFAULT 0;

    IF NEW.KayitDurumu = 'Aktif' THEN

        SELECT COUNT(*)
        INTO v_sayac
        FROM DersKayitlari dk
        INNER JOIN DersAcilislari da_eski
            ON dk.DersAcilisID = da_eski.DersAcilisID
        INNER JOIN DersAcilislari da_yeni
            ON da_yeni.DersAcilisID = NEW.DersAcilisID
        WHERE dk.OgrenciID = NEW.OgrenciID
          AND da_eski.DersID = da_yeni.DersID
          AND da_eski.DonemID = da_yeni.DonemID
          AND dk.KayitDurumu = 'Aktif'
          AND dk.DersKayitID <> OLD.DersKayitID;

        IF v_sayac > 0 THEN
            SIGNAL SQLSTATE '45000'
            SET MESSAGE_TEXT =
                'Ogrenci ayni dersin baska bir subesine zaten kayitli.';
        END IF;

    END IF;
END */;;
DELIMITER ;
/*!50003 SET sql_mode              = @saved_sql_mode */ ;
/*!50003 SET character_set_client  = @saved_cs_client */ ;
/*!50003 SET character_set_results = @saved_cs_results */ ;
/*!50003 SET collation_connection  = @saved_col_connection */ ;

--
-- Table structure for table `dersler`
--

DROP TABLE IF EXISTS `dersler`;
/*!40101 SET @saved_cs_client     = @@character_set_client */;
/*!50503 SET character_set_client = utf8mb4 */;
CREATE TABLE `dersler` (
  `DersID` int NOT NULL AUTO_INCREMENT,
  `BolumID` int NOT NULL,
  `DersKodu` varchar(20) COLLATE utf8mb4_turkish_ci NOT NULL,
  `DersAdi` varchar(100) COLLATE utf8mb4_turkish_ci NOT NULL,
  `AKTS` tinyint NOT NULL,
  `TeorikSaat` tinyint NOT NULL,
  `UygulamaSaat` tinyint NOT NULL,
  `Aciklama` varchar(200) COLLATE utf8mb4_turkish_ci DEFAULT NULL,
  PRIMARY KEY (`DersID`),
  UNIQUE KEY `DersKodu_UNIQUE` (`DersKodu`),
  KEY `fk_dersler_bolumler_idx` (`BolumID`),
  CONSTRAINT `fk_dersler_bolumler` FOREIGN KEY (`BolumID`) REFERENCES `bolumler` (`BolumID`)
) ENGINE=InnoDB AUTO_INCREMENT=4 DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_turkish_ci;
/*!40101 SET character_set_client = @saved_cs_client */;

--
-- Table structure for table `devamsizliklar`
--

DROP TABLE IF EXISTS `devamsizliklar`;
/*!40101 SET @saved_cs_client     = @@character_set_client */;
/*!50503 SET character_set_client = utf8mb4 */;
CREATE TABLE `devamsizliklar` (
  `DevamsizlikID` int NOT NULL AUTO_INCREMENT,
  `DersKayitID` int NOT NULL,
  `DevamsizGun` date NOT NULL,
  `DersSaati` tinyint NOT NULL,
  `Durum` varchar(20) COLLATE utf8mb4_turkish_ci NOT NULL,
  `Aciklama` varchar(200) COLLATE utf8mb4_turkish_ci DEFAULT NULL,
  PRIMARY KEY (`DevamsizlikID`),
  KEY `fk_devamsizliklar_derskayitlari_idx` (`DersKayitID`),
  CONSTRAINT `fk_devamsizliklar_derskayitlari` FOREIGN KEY (`DersKayitID`) REFERENCES `derskayitlari` (`DersKayitID`),
  CONSTRAINT `chk_devamsizlik_ders_saati` CHECK ((`DersSaati` > 0))
) ENGINE=InnoDB AUTO_INCREMENT=2 DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_turkish_ci;
/*!40101 SET character_set_client = @saved_cs_client */;

--
-- Table structure for table `donemler`
--

DROP TABLE IF EXISTS `donemler`;
/*!40101 SET @saved_cs_client     = @@character_set_client */;
/*!50503 SET character_set_client = utf8mb4 */;
CREATE TABLE `donemler` (
  `DonemID` int NOT NULL AUTO_INCREMENT,
  `DonemAdi` varchar(30) COLLATE utf8mb4_turkish_ci NOT NULL,
  `AkademikYil` varchar(9) COLLATE utf8mb4_turkish_ci NOT NULL,
  `BaslangicTarihi` date NOT NULL,
  `BitisTarihi` date NOT NULL,
  `AktifMi` tinyint(1) NOT NULL DEFAULT '0',
  PRIMARY KEY (`DonemID`),
  CONSTRAINT `chk_donem_tarih` CHECK ((`BitisTarihi` >= `BaslangicTarihi`))
) ENGINE=InnoDB AUTO_INCREMENT=2 DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_turkish_ci;
/*!40101 SET character_set_client = @saved_cs_client */;

--
-- Table structure for table `fakulteler`
--

DROP TABLE IF EXISTS `fakulteler`;
/*!40101 SET @saved_cs_client     = @@character_set_client */;
/*!50503 SET character_set_client = utf8mb4 */;
CREATE TABLE `fakulteler` (
  `FakulteID` int NOT NULL AUTO_INCREMENT,
  `FakulteAdi` varchar(100) COLLATE utf8mb4_turkish_ci NOT NULL,
  `Aciklama` varchar(200) COLLATE utf8mb4_turkish_ci DEFAULT NULL,
  PRIMARY KEY (`FakulteID`),
  UNIQUE KEY `FakultеAdi_UNIQUE` (`FakulteAdi`)
) ENGINE=InnoDB AUTO_INCREMENT=2 DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_turkish_ci;
/*!40101 SET character_set_client = @saved_cs_client */;

--
-- Table structure for table `kullanicilar`
--

DROP TABLE IF EXISTS `kullanicilar`;
/*!40101 SET @saved_cs_client     = @@character_set_client */;
/*!50503 SET character_set_client = utf8mb4 */;
CREATE TABLE `kullanicilar` (
  `KullaniciID` int NOT NULL AUTO_INCREMENT,
  `RolID` int NOT NULL,
  `KullaniciAdi` varchar(50) COLLATE utf8mb4_turkish_ci NOT NULL,
  `Eposta` varchar(100) COLLATE utf8mb4_turkish_ci NOT NULL,
  `SifreHash` varchar(255) COLLATE utf8mb4_turkish_ci NOT NULL,
  `AktifMi` tinyint(1) NOT NULL DEFAULT '1',
  `OlusturmaTarihi` datetime NOT NULL DEFAULT CURRENT_TIMESTAMP,
  PRIMARY KEY (`KullaniciID`),
  UNIQUE KEY `KullaniciAdi_UNIQUE` (`KullaniciAdi`),
  UNIQUE KEY `Eposta_UNIQUE` (`Eposta`),
  KEY `fk_kullanicilar_roller_idx` (`RolID`),
  CONSTRAINT `fk_kullanicilar_roller` FOREIGN KEY (`RolID`) REFERENCES `roller` (`RolID`)
) ENGINE=InnoDB AUTO_INCREMENT=14 DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_turkish_ci;
/*!40101 SET character_set_client = @saved_cs_client */;

--
-- Table structure for table `notlar`
--

DROP TABLE IF EXISTS `notlar`;
/*!40101 SET @saved_cs_client     = @@character_set_client */;
/*!50503 SET character_set_client = utf8mb4 */;
CREATE TABLE `notlar` (
  `NotID` int NOT NULL AUTO_INCREMENT,
  `DersKayitID` int NOT NULL,
  `SinavID` int NOT NULL,
  `Puan` decimal(5,2) NOT NULL,
  `Aciklama` varchar(200) COLLATE utf8mb4_turkish_ci DEFAULT NULL,
  PRIMARY KEY (`NotID`),
  UNIQUE KEY `uq_notlar_derskayit_sinav` (`DersKayitID`,`SinavID`),
  KEY `fk_notlar_sinavlar_idx` (`SinavID`),
  CONSTRAINT `fk_notlar_derskayitlari` FOREIGN KEY (`DersKayitID`) REFERENCES `derskayitlari` (`DersKayitID`),
  CONSTRAINT `fk_notlar_sinavlar` FOREIGN KEY (`SinavID`) REFERENCES `sinavlar` (`SinavID`),
  CONSTRAINT `chk_not_puan` CHECK (((`Puan` >= 0) and (`Puan` <= 100)))
) ENGINE=InnoDB AUTO_INCREMENT=6 DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_turkish_ci;
/*!40101 SET character_set_client = @saved_cs_client */;
/*!50003 SET @saved_cs_client      = @@character_set_client */ ;
/*!50003 SET @saved_cs_results     = @@character_set_results */ ;
/*!50003 SET @saved_col_connection = @@collation_connection */ ;
/*!50003 SET character_set_client  = utf8mb4 */ ;
/*!50003 SET character_set_results = utf8mb4 */ ;
/*!50003 SET collation_connection  = utf8mb4_0900_ai_ci */ ;
/*!50003 SET @saved_sql_mode       = @@sql_mode */ ;
/*!50003 SET sql_mode              = 'ONLY_FULL_GROUP_BY,STRICT_TRANS_TABLES,NO_ZERO_IN_DATE,NO_ZERO_DATE,ERROR_FOR_DIVISION_BY_ZERO,NO_ENGINE_SUBSTITUTION' */ ;
DELIMITER ;;
/*!50003 CREATE*/ /*!50017 */ /*!50003 TRIGGER `trg_not_ders_kontrol` BEFORE INSERT ON `notlar` FOR EACH ROW BEGIN
    IF NOT EXISTS (
        SELECT 1
        FROM DersKayitlari AS dk
        INNER JOIN Sinavlar AS s
            ON s.SinavID = NEW.SinavID
        WHERE dk.DersKayitID = NEW.DersKayitID
          AND dk.DersAcilisID = s.DersAcilisID
    ) THEN
        SIGNAL SQLSTATE '45000'
        SET MESSAGE_TEXT = 'Ders kaydi ve sinav ayni ders acilisina ait olmalidir';
    END IF;
END */;;
DELIMITER ;
/*!50003 SET sql_mode              = @saved_sql_mode */ ;
/*!50003 SET character_set_client  = @saved_cs_client */ ;
/*!50003 SET character_set_results = @saved_cs_results */ ;
/*!50003 SET collation_connection  = @saved_col_connection */ ;
/*!50003 SET @saved_cs_client      = @@character_set_client */ ;
/*!50003 SET @saved_cs_results     = @@character_set_results */ ;
/*!50003 SET @saved_col_connection = @@collation_connection */ ;
/*!50003 SET character_set_client  = utf8mb4 */ ;
/*!50003 SET character_set_results = utf8mb4 */ ;
/*!50003 SET collation_connection  = utf8mb4_0900_ai_ci */ ;
/*!50003 SET @saved_sql_mode       = @@sql_mode */ ;
/*!50003 SET sql_mode              = 'ONLY_FULL_GROUP_BY,STRICT_TRANS_TABLES,NO_ZERO_IN_DATE,NO_ZERO_DATE,ERROR_FOR_DIVISION_BY_ZERO,NO_ENGINE_SUBSTITUTION' */ ;
DELIMITER ;;
/*!50003 CREATE*/ /*!50017 */ /*!50003 TRIGGER `trg_not_ders_guncelleme_kontrol` BEFORE UPDATE ON `notlar` FOR EACH ROW BEGIN
    IF NOT EXISTS (
        SELECT 1
        FROM DersKayitlari AS dk
        INNER JOIN Sinavlar AS s
            ON s.SinavID = NEW.SinavID
        WHERE dk.DersKayitID = NEW.DersKayitID
          AND dk.DersAcilisID = s.DersAcilisID
    ) THEN
        SIGNAL SQLSTATE '45000'
        SET MESSAGE_TEXT = 'Ders kaydi ve sinav ayni ders acilisina ait olmalidir';
    END IF;
END */;;
DELIMITER ;
/*!50003 SET sql_mode              = @saved_sql_mode */ ;
/*!50003 SET character_set_client  = @saved_cs_client */ ;
/*!50003 SET character_set_results = @saved_cs_results */ ;
/*!50003 SET collation_connection  = @saved_col_connection */ ;

--
-- Table structure for table `ogrenciler`
--

DROP TABLE IF EXISTS `ogrenciler`;
/*!40101 SET @saved_cs_client     = @@character_set_client */;
/*!50503 SET character_set_client = utf8mb4 */;
CREATE TABLE `ogrenciler` (
  `OgrenciID` int NOT NULL AUTO_INCREMENT,
  `KullaniciID` int NOT NULL,
  `BolumID` int NOT NULL,
  `OgrenciNo` varchar(20) COLLATE utf8mb4_turkish_ci NOT NULL,
  `KayitTarihi` date NOT NULL,
  `Sinif` tinyint NOT NULL,
  `GANO` decimal(3,2) NOT NULL DEFAULT '0.00',
  PRIMARY KEY (`OgrenciID`),
  UNIQUE KEY `KullaniciID_UNIQUE` (`KullaniciID`),
  UNIQUE KEY `OgrenciNo_UNIQUE` (`OgrenciNo`),
  KEY `fk_ogrenciler_bolumler_idx` (`BolumID`),
  CONSTRAINT `fk_ogrenciler_bolumler` FOREIGN KEY (`BolumID`) REFERENCES `bolumler` (`BolumID`),
  CONSTRAINT `fk_ogrenciler_kullanicilar` FOREIGN KEY (`KullaniciID`) REFERENCES `kullanicilar` (`KullaniciID`),
  CONSTRAINT `chk_ogrenci_gano` CHECK (((`GANO` >= 0) and (`GANO` <= 4.00))),
  CONSTRAINT `chk_ogrenci_sinif` CHECK ((`Sinif` between 1 and 8))
) ENGINE=InnoDB AUTO_INCREMENT=8 DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_turkish_ci;
/*!40101 SET character_set_client = @saved_cs_client */;

--
-- Table structure for table `roller`
--

DROP TABLE IF EXISTS `roller`;
/*!40101 SET @saved_cs_client     = @@character_set_client */;
/*!50503 SET character_set_client = utf8mb4 */;
CREATE TABLE `roller` (
  `RolID` int NOT NULL AUTO_INCREMENT,
  `RolAdi` varchar(45) COLLATE utf8mb4_turkish_ci NOT NULL,
  `Aciklama` varchar(150) COLLATE utf8mb4_turkish_ci DEFAULT NULL,
  PRIMARY KEY (`RolID`),
  UNIQUE KEY `RolAdi_UNIQUE` (`RolAdi`)
) ENGINE=InnoDB AUTO_INCREMENT=4 DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_turkish_ci;
/*!40101 SET character_set_client = @saved_cs_client */;

--
-- Table structure for table `sinavlar`
--

DROP TABLE IF EXISTS `sinavlar`;
/*!40101 SET @saved_cs_client     = @@character_set_client */;
/*!50503 SET character_set_client = utf8mb4 */;
CREATE TABLE `sinavlar` (
  `SinavID` int NOT NULL AUTO_INCREMENT,
  `DersAcilisID` int NOT NULL,
  `SinavAdi` varchar(50) COLLATE utf8mb4_turkish_ci NOT NULL,
  `SinavTuru` varchar(20) COLLATE utf8mb4_turkish_ci NOT NULL,
  `SinavTarihi` date NOT NULL,
  `EtkiYuzdesi` decimal(5,2) NOT NULL,
  PRIMARY KEY (`SinavID`),
  KEY `fk_sinavlar_dersacilislari_idx` (`DersAcilisID`),
  CONSTRAINT `fk_sinavlar_dersacilislari` FOREIGN KEY (`DersAcilisID`) REFERENCES `dersacilislari` (`DersAcilisID`),
  CONSTRAINT `chk_sinav_etki` CHECK (((`EtkiYuzdesi` >= 0) and (`EtkiYuzdesi` <= 100)))
) ENGINE=InnoDB AUTO_INCREMENT=3 DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_turkish_ci;
/*!40101 SET character_set_client = @saved_cs_client */;

--
-- Temporary view structure for view `vw_akademisyendersleri`
--

DROP TABLE IF EXISTS `vw_akademisyendersleri`;
/*!50001 DROP VIEW IF EXISTS `vw_akademisyendersleri`*/;
SET @saved_cs_client     = @@character_set_client;
/*!50503 SET character_set_client = utf8mb4 */;
/*!50001 CREATE VIEW `vw_akademisyendersleri` AS SELECT
 1 AS `AkademisyenID`,
 1 AS `SicilNo`,
 1 AS `Unvan`,
 1 AS `KullaniciAdi`,
 1 AS `BolumAdi`,
 1 AS `DersKodu`,
 1 AS `DersAdi`,
 1 AS `DonemAdi`,
 1 AS `AkademikYil`,
 1 AS `SubeKodu`*/;
SET character_set_client = @saved_cs_client;

--
-- Temporary view structure for view `vw_bolumogrenciistatistik`
--

DROP TABLE IF EXISTS `vw_bolumogrenciistatistik`;
/*!50001 DROP VIEW IF EXISTS `vw_bolumogrenciistatistik`*/;
SET @saved_cs_client     = @@character_set_client;
/*!50503 SET character_set_client = utf8mb4 */;
/*!50001 CREATE VIEW `vw_bolumogrenciistatistik` AS SELECT
 1 AS `BolumID`,
 1 AS `BolumAdi`,
 1 AS `FakulteAdi`,
 1 AS `OgrenciSayisi`,
 1 AS `BolumGANOOrtalamasi`,
 1 AS `AktifSinifSayisi`*/;
SET character_set_client = @saved_cs_client;

--
-- Temporary view structure for view `vw_dersbasari`
--

DROP TABLE IF EXISTS `vw_dersbasari`;
/*!50001 DROP VIEW IF EXISTS `vw_dersbasari`*/;
SET @saved_cs_client     = @@character_set_client;
/*!50503 SET character_set_client = utf8mb4 */;
/*!50001 CREATE VIEW `vw_dersbasari` AS SELECT
 1 AS `DersID`,
 1 AS `DersKodu`,
 1 AS `DersAdi`,
 1 AS `BolumAdi`,
 1 AS `KayitliOgrenciSayisi`,
 1 AS `NotOrtalamasi`*/;
SET character_set_client = @saved_cs_client;

--
-- Temporary view structure for view `vw_ogrencidetay`
--

DROP TABLE IF EXISTS `vw_ogrencidetay`;
/*!50001 DROP VIEW IF EXISTS `vw_ogrencidetay`*/;
SET @saved_cs_client     = @@character_set_client;
/*!50503 SET character_set_client = utf8mb4 */;
/*!50001 CREATE VIEW `vw_ogrencidetay` AS SELECT
 1 AS `OgrenciID`,
 1 AS `OgrenciNo`,
 1 AS `KullaniciAdi`,
 1 AS `Eposta`,
 1 AS `Sinif`,
 1 AS `GANO`,
 1 AS `BolumAdi`,
 1 AS `FakulteAdi`*/;
SET character_set_client = @saved_cs_client;

--
-- Temporary view structure for view `vw_ogrencidevamsizlik`
--

DROP TABLE IF EXISTS `vw_ogrencidevamsizlik`;
/*!50001 DROP VIEW IF EXISTS `vw_ogrencidevamsizlik`*/;
SET @saved_cs_client     = @@character_set_client;
/*!50503 SET character_set_client = utf8mb4 */;
/*!50001 CREATE VIEW `vw_ogrencidevamsizlik` AS SELECT
 1 AS `OgrenciNo`,
 1 AS `KullaniciAdi`,
 1 AS `DersKodu`,
 1 AS `DersAdi`,
 1 AS `DevamsizlikKayitSayisi`,
 1 AS `ToplamDevamsizlikSaati`*/;
SET character_set_client = @saved_cs_client;

--
-- Temporary view structure for view `vw_ogrencigizlibilgiler`
--

DROP TABLE IF EXISTS `vw_ogrencigizlibilgiler`;
/*!50001 DROP VIEW IF EXISTS `vw_ogrencigizlibilgiler`*/;
SET @saved_cs_client     = @@character_set_client;
/*!50503 SET character_set_client = utf8mb4 */;
/*!50001 CREATE VIEW `vw_ogrencigizlibilgiler` AS SELECT
 1 AS `OgrenciID`,
 1 AS `OgrenciNo`,
 1 AS `KullaniciAdi`,
 1 AS `MaskeliEposta`,
 1 AS `Sinif`,
 1 AS `GANO`,
 1 AS `BolumAdi`*/;
SET character_set_client = @saved_cs_client;

--
-- Dumping routines for database 'akademik360'
--
/*!50003 DROP FUNCTION IF EXISTS `fn_BasariDurumu` */;
/*!50003 SET @saved_cs_client      = @@character_set_client */ ;
/*!50003 SET @saved_cs_results     = @@character_set_results */ ;
/*!50003 SET @saved_col_connection = @@collation_connection */ ;
/*!50003 SET character_set_client  = utf8mb4 */ ;
/*!50003 SET character_set_results = utf8mb4 */ ;
/*!50003 SET collation_connection  = utf8mb4_0900_ai_ci */ ;
/*!50003 SET @saved_sql_mode       = @@sql_mode */ ;
/*!50003 SET sql_mode              = 'ONLY_FULL_GROUP_BY,STRICT_TRANS_TABLES,NO_ZERO_IN_DATE,NO_ZERO_DATE,ERROR_FOR_DIVISION_BY_ZERO,NO_ENGINE_SUBSTITUTION' */ ;
DELIMITER ;;
CREATE  FUNCTION `fn_BasariDurumu`(p_Puan DECIMAL(5,2)) RETURNS varchar(20) CHARSET utf8mb4 COLLATE utf8mb4_turkish_ci
    DETERMINISTIC
BEGIN
    RETURN CASE
        WHEN p_Puan IS NULL OR p_Puan < 0 OR p_Puan > 100
            THEN 'Gecersiz Puan'
        WHEN p_Puan >= 50
            THEN 'Basarili'
        ELSE 'Basarisiz'
    END;
END ;;
DELIMITER ;
/*!50003 SET sql_mode              = @saved_sql_mode */ ;
/*!50003 SET character_set_client  = @saved_cs_client */ ;
/*!50003 SET character_set_results = @saved_cs_results */ ;
/*!50003 SET collation_connection  = @saved_col_connection */ ;
/*!50003 DROP FUNCTION IF EXISTS `fn_HarfNotu` */;
/*!50003 SET @saved_cs_client      = @@character_set_client */ ;
/*!50003 SET @saved_cs_results     = @@character_set_results */ ;
/*!50003 SET @saved_col_connection = @@collation_connection */ ;
/*!50003 SET character_set_client  = utf8mb4 */ ;
/*!50003 SET character_set_results = utf8mb4 */ ;
/*!50003 SET collation_connection  = utf8mb4_0900_ai_ci */ ;
/*!50003 SET @saved_sql_mode       = @@sql_mode */ ;
/*!50003 SET sql_mode              = 'ONLY_FULL_GROUP_BY,STRICT_TRANS_TABLES,NO_ZERO_IN_DATE,NO_ZERO_DATE,ERROR_FOR_DIVISION_BY_ZERO,NO_ENGINE_SUBSTITUTION' */ ;
DELIMITER ;;
CREATE  FUNCTION `fn_HarfNotu`(p_Puan DECIMAL(5,2)) RETURNS varchar(2) CHARSET utf8mb4 COLLATE utf8mb4_turkish_ci
    DETERMINISTIC
BEGIN
    RETURN CASE
        WHEN p_Puan IS NULL OR p_Puan < 0 OR p_Puan > 100 THEN NULL
        WHEN p_Puan >= 90 THEN 'AA'
        WHEN p_Puan >= 85 THEN 'BA'
        WHEN p_Puan >= 80 THEN 'BB'
        WHEN p_Puan >= 70 THEN 'CB'
        WHEN p_Puan >= 60 THEN 'CC'
        WHEN p_Puan >= 50 THEN 'DC'
        ELSE 'FF'
    END;
END ;;
DELIMITER ;
/*!50003 SET sql_mode              = @saved_sql_mode */ ;
/*!50003 SET character_set_client  = @saved_cs_client */ ;
/*!50003 SET character_set_results = @saved_cs_results */ ;
/*!50003 SET collation_connection  = @saved_col_connection */ ;
/*!50003 DROP PROCEDURE IF EXISTS `sp_BolumBasariRaporu` */;
/*!50003 SET @saved_cs_client      = @@character_set_client */ ;
/*!50003 SET @saved_cs_results     = @@character_set_results */ ;
/*!50003 SET @saved_col_connection = @@collation_connection */ ;
/*!50003 SET character_set_client  = utf8mb4 */ ;
/*!50003 SET character_set_results = utf8mb4 */ ;
/*!50003 SET collation_connection  = utf8mb4_0900_ai_ci */ ;
/*!50003 SET @saved_sql_mode       = @@sql_mode */ ;
/*!50003 SET sql_mode              = 'ONLY_FULL_GROUP_BY,STRICT_TRANS_TABLES,NO_ZERO_IN_DATE,NO_ZERO_DATE,ERROR_FOR_DIVISION_BY_ZERO,NO_ENGINE_SUBSTITUTION' */ ;
DELIMITER ;;
CREATE  PROCEDURE `sp_BolumBasariRaporu`(
    IN p_AkademikYil VARCHAR(9),
    IN p_DonemAdi VARCHAR(30)
)
BEGIN
    SELECT
        b.BolumAdi,
        d.DersKodu,
        d.DersAdi,
        COUNT(DISTINCT dk.DersKayitID) AS KayitliOgrenciSayisi,
        ROUND(AVG(n.Puan), 2) AS SinavNotuOrtalamasi
    FROM Bolumler b
    INNER JOIN Dersler d
        ON b.BolumID = d.BolumID
    INNER JOIN DersAcilislari da
        ON d.DersID = da.DersID
    INNER JOIN Donemler dn
        ON da.DonemID = dn.DonemID
    LEFT JOIN DersKayitlari dk
        ON da.DersAcilisID = dk.DersAcilisID
    LEFT JOIN Notlar n
        ON dk.DersKayitID = n.DersKayitID
    WHERE dn.AkademikYil = p_AkademikYil
      AND dn.DonemAdi = p_DonemAdi
    GROUP BY
        b.BolumID,
        b.BolumAdi,
        d.DersID,
        d.DersKodu,
        d.DersAdi
    ORDER BY b.BolumAdi, d.DersKodu;
END ;;
DELIMITER ;
/*!50003 SET sql_mode              = @saved_sql_mode */ ;
/*!50003 SET character_set_client  = @saved_cs_client */ ;
/*!50003 SET character_set_results = @saved_cs_results */ ;
/*!50003 SET collation_connection  = @saved_col_connection */ ;
/*!50003 DROP PROCEDURE IF EXISTS `sp_OgrenciDonemDersleri` */;
/*!50003 SET @saved_cs_client      = @@character_set_client */ ;
/*!50003 SET @saved_cs_results     = @@character_set_results */ ;
/*!50003 SET @saved_col_connection = @@collation_connection */ ;
/*!50003 SET character_set_client  = utf8mb4 */ ;
/*!50003 SET character_set_results = utf8mb4 */ ;
/*!50003 SET collation_connection  = utf8mb4_0900_ai_ci */ ;
/*!50003 SET @saved_sql_mode       = @@sql_mode */ ;
/*!50003 SET sql_mode              = 'ONLY_FULL_GROUP_BY,STRICT_TRANS_TABLES,NO_ZERO_IN_DATE,NO_ZERO_DATE,ERROR_FOR_DIVISION_BY_ZERO,NO_ENGINE_SUBSTITUTION' */ ;
DELIMITER ;;
CREATE  PROCEDURE `sp_OgrenciDonemDersleri`(
    IN p_OgrenciNo VARCHAR(20),
    IN p_AkademikYil VARCHAR(9),
    IN p_DonemAdi VARCHAR(30)
)
BEGIN
    SELECT
        o.OgrenciNo,
        d.DersKodu,
        d.DersAdi,
        d.AKTS,
        dn.DonemAdi,
        dn.AkademikYil,
        da.SubeKodu,
        dk.KayitDurumu
    FROM Ogrenciler o
    INNER JOIN DersKayitlari dk
        ON o.OgrenciID = dk.OgrenciID
    INNER JOIN DersAcilislari da
        ON dk.DersAcilisID = da.DersAcilisID
    INNER JOIN Dersler d
        ON da.DersID = d.DersID
    INNER JOIN Donemler dn
        ON da.DonemID = dn.DonemID
    WHERE o.OgrenciNo = p_OgrenciNo
      AND dn.AkademikYil = p_AkademikYil
      AND dn.DonemAdi = p_DonemAdi;
END ;;
DELIMITER ;
/*!50003 SET sql_mode              = @saved_sql_mode */ ;
/*!50003 SET character_set_client  = @saved_cs_client */ ;
/*!50003 SET character_set_results = @saved_cs_results */ ;
/*!50003 SET collation_connection  = @saved_col_connection */ ;

--
-- Final view structure for view `vw_akademisyendersleri`
--

/*!50001 DROP VIEW IF EXISTS `vw_akademisyendersleri`*/;
/*!50001 SET @saved_cs_client          = @@character_set_client */;
/*!50001 SET @saved_cs_results         = @@character_set_results */;
/*!50001 SET @saved_col_connection     = @@collation_connection */;
/*!50001 SET character_set_client      = utf8mb4 */;
/*!50001 SET character_set_results     = utf8mb4 */;
/*!50001 SET collation_connection      = utf8mb4_0900_ai_ci */;
/*!50001 CREATE ALGORITHM=UNDEFINED */
/*!50013  SQL SECURITY DEFINER */
/*!50001 VIEW `vw_akademisyendersleri` AS select `a`.`AkademisyenID` AS `AkademisyenID`,`a`.`SicilNo` AS `SicilNo`,`a`.`Unvan` AS `Unvan`,`k`.`KullaniciAdi` AS `KullaniciAdi`,`b`.`BolumAdi` AS `BolumAdi`,`d`.`DersKodu` AS `DersKodu`,`d`.`DersAdi` AS `DersAdi`,`dn`.`DonemAdi` AS `DonemAdi`,`dn`.`AkademikYil` AS `AkademikYil`,`da`.`SubeKodu` AS `SubeKodu` from (((((`akademisyenler` `a` join `kullanicilar` `k` on((`a`.`KullaniciID` = `k`.`KullaniciID`))) join `bolumler` `b` on((`a`.`BolumID` = `b`.`BolumID`))) join `dersacilislari` `da` on((`a`.`AkademisyenID` = `da`.`AkademisyenID`))) join `dersler` `d` on((`da`.`DersID` = `d`.`DersID`))) join `donemler` `dn` on((`da`.`DonemID` = `dn`.`DonemID`))) */;
/*!50001 SET character_set_client      = @saved_cs_client */;
/*!50001 SET character_set_results     = @saved_cs_results */;
/*!50001 SET collation_connection      = @saved_col_connection */;

--
-- Final view structure for view `vw_bolumogrenciistatistik`
--

/*!50001 DROP VIEW IF EXISTS `vw_bolumogrenciistatistik`*/;
/*!50001 SET @saved_cs_client          = @@character_set_client */;
/*!50001 SET @saved_cs_results         = @@character_set_results */;
/*!50001 SET @saved_col_connection     = @@collation_connection */;
/*!50001 SET character_set_client      = utf8mb4 */;
/*!50001 SET character_set_results     = utf8mb4 */;
/*!50001 SET collation_connection      = utf8mb4_0900_ai_ci */;
/*!50001 CREATE ALGORITHM=UNDEFINED */
/*!50013  SQL SECURITY DEFINER */
/*!50001 VIEW `vw_bolumogrenciistatistik` AS select `b`.`BolumID` AS `BolumID`,`b`.`BolumAdi` AS `BolumAdi`,`f`.`FakulteAdi` AS `FakulteAdi`,count(`o`.`OgrenciID`) AS `OgrenciSayisi`,round(avg(`o`.`GANO`),2) AS `BolumGANOOrtalamasi`,count(distinct `o`.`Sinif`) AS `AktifSinifSayisi` from ((`bolumler` `b` join `fakulteler` `f` on((`b`.`FakulteID` = `f`.`FakulteID`))) left join `ogrenciler` `o` on((`b`.`BolumID` = `o`.`BolumID`))) group by `b`.`BolumID`,`b`.`BolumAdi`,`f`.`FakulteAdi` */;
/*!50001 SET character_set_client      = @saved_cs_client */;
/*!50001 SET character_set_results     = @saved_cs_results */;
/*!50001 SET collation_connection      = @saved_col_connection */;

--
-- Final view structure for view `vw_dersbasari`
--

/*!50001 DROP VIEW IF EXISTS `vw_dersbasari`*/;
/*!50001 SET @saved_cs_client          = @@character_set_client */;
/*!50001 SET @saved_cs_results         = @@character_set_results */;
/*!50001 SET @saved_col_connection     = @@collation_connection */;
/*!50001 SET character_set_client      = utf8mb4 */;
/*!50001 SET character_set_results     = utf8mb4 */;
/*!50001 SET collation_connection      = utf8mb4_0900_ai_ci */;
/*!50001 CREATE ALGORITHM=UNDEFINED */
/*!50013  SQL SECURITY DEFINER */
/*!50001 VIEW `vw_dersbasari` AS select `d`.`DersID` AS `DersID`,`d`.`DersKodu` AS `DersKodu`,`d`.`DersAdi` AS `DersAdi`,`b`.`BolumAdi` AS `BolumAdi`,count(distinct `dk`.`DersKayitID`) AS `KayitliOgrenciSayisi`,round(avg(`n`.`Puan`),2) AS `NotOrtalamasi` from ((((`dersler` `d` join `bolumler` `b` on((`d`.`BolumID` = `b`.`BolumID`))) left join `dersacilislari` `da` on((`d`.`DersID` = `da`.`DersID`))) left join `derskayitlari` `dk` on((`da`.`DersAcilisID` = `dk`.`DersAcilisID`))) left join `notlar` `n` on((`dk`.`DersKayitID` = `n`.`DersKayitID`))) group by `d`.`DersID`,`d`.`DersKodu`,`d`.`DersAdi`,`b`.`BolumAdi` */;
/*!50001 SET character_set_client      = @saved_cs_client */;
/*!50001 SET character_set_results     = @saved_cs_results */;
/*!50001 SET collation_connection      = @saved_col_connection */;

--
-- Final view structure for view `vw_ogrencidetay`
--

/*!50001 DROP VIEW IF EXISTS `vw_ogrencidetay`*/;
/*!50001 SET @saved_cs_client          = @@character_set_client */;
/*!50001 SET @saved_cs_results         = @@character_set_results */;
/*!50001 SET @saved_col_connection     = @@collation_connection */;
/*!50001 SET character_set_client      = utf8mb4 */;
/*!50001 SET character_set_results     = utf8mb4 */;
/*!50001 SET collation_connection      = utf8mb4_0900_ai_ci */;
/*!50001 CREATE ALGORITHM=UNDEFINED */
/*!50013  SQL SECURITY DEFINER */
/*!50001 VIEW `vw_ogrencidetay` AS select `o`.`OgrenciID` AS `OgrenciID`,`o`.`OgrenciNo` AS `OgrenciNo`,`k`.`KullaniciAdi` AS `KullaniciAdi`,`k`.`Eposta` AS `Eposta`,`o`.`Sinif` AS `Sinif`,`o`.`GANO` AS `GANO`,`b`.`BolumAdi` AS `BolumAdi`,`f`.`FakulteAdi` AS `FakulteAdi` from (((`ogrenciler` `o` join `kullanicilar` `k` on((`o`.`KullaniciID` = `k`.`KullaniciID`))) join `bolumler` `b` on((`o`.`BolumID` = `b`.`BolumID`))) join `fakulteler` `f` on((`b`.`FakulteID` = `f`.`FakulteID`))) */;
/*!50001 SET character_set_client      = @saved_cs_client */;
/*!50001 SET character_set_results     = @saved_cs_results */;
/*!50001 SET collation_connection      = @saved_col_connection */;

--
-- Final view structure for view `vw_ogrencidevamsizlik`
--

/*!50001 DROP VIEW IF EXISTS `vw_ogrencidevamsizlik`*/;
/*!50001 SET @saved_cs_client          = @@character_set_client */;
/*!50001 SET @saved_cs_results         = @@character_set_results */;
/*!50001 SET @saved_col_connection     = @@collation_connection */;
/*!50001 SET character_set_client      = utf8mb4 */;
/*!50001 SET character_set_results     = utf8mb4 */;
/*!50001 SET collation_connection      = utf8mb4_0900_ai_ci */;
/*!50001 CREATE ALGORITHM=UNDEFINED */
/*!50013  SQL SECURITY DEFINER */
/*!50001 VIEW `vw_ogrencidevamsizlik` AS select `o`.`OgrenciNo` AS `OgrenciNo`,`k`.`KullaniciAdi` AS `KullaniciAdi`,`d`.`DersKodu` AS `DersKodu`,`d`.`DersAdi` AS `DersAdi`,count(`dev`.`DevamsizlikID`) AS `DevamsizlikKayitSayisi`,coalesce(sum(`dev`.`DersSaati`),0) AS `ToplamDevamsizlikSaati` from (((((`ogrenciler` `o` join `kullanicilar` `k` on((`o`.`KullaniciID` = `k`.`KullaniciID`))) join `derskayitlari` `dk` on((`o`.`OgrenciID` = `dk`.`OgrenciID`))) join `dersacilislari` `da` on((`dk`.`DersAcilisID` = `da`.`DersAcilisID`))) join `dersler` `d` on((`da`.`DersID` = `d`.`DersID`))) left join `devamsizliklar` `dev` on((`dk`.`DersKayitID` = `dev`.`DersKayitID`))) group by `o`.`OgrenciID`,`o`.`OgrenciNo`,`k`.`KullaniciAdi`,`d`.`DersID`,`d`.`DersKodu`,`d`.`DersAdi` */;
/*!50001 SET character_set_client      = @saved_cs_client */;
/*!50001 SET character_set_results     = @saved_cs_results */;
/*!50001 SET collation_connection      = @saved_col_connection */;

--
-- Final view structure for view `vw_ogrencigizlibilgiler`
--

/*!50001 DROP VIEW IF EXISTS `vw_ogrencigizlibilgiler`*/;
/*!50001 SET @saved_cs_client          = @@character_set_client */;
/*!50001 SET @saved_cs_results         = @@character_set_results */;
/*!50001 SET @saved_col_connection     = @@collation_connection */;
/*!50001 SET character_set_client      = utf8mb4 */;
/*!50001 SET character_set_results     = utf8mb4 */;
/*!50001 SET collation_connection      = utf8mb4_0900_ai_ci */;
/*!50001 CREATE ALGORITHM=UNDEFINED */
/*!50013  SQL SECURITY DEFINER */
/*!50001 VIEW `vw_ogrencigizlibilgiler` AS select `o`.`OgrenciID` AS `OgrenciID`,`o`.`OgrenciNo` AS `OgrenciNo`,`k`.`KullaniciAdi` AS `KullaniciAdi`,concat(left(`k`.`Eposta`,1),'***@',substring_index(`k`.`Eposta`,'@',-(1))) AS `MaskeliEposta`,`o`.`Sinif` AS `Sinif`,`o`.`GANO` AS `GANO`,`b`.`BolumAdi` AS `BolumAdi` from ((`ogrenciler` `o` join `kullanicilar` `k` on((`o`.`KullaniciID` = `k`.`KullaniciID`))) join `bolumler` `b` on((`o`.`BolumID` = `b`.`BolumID`))) */;
/*!50001 SET character_set_client      = @saved_cs_client */;
/*!50001 SET character_set_results     = @saved_cs_results */;
/*!50001 SET collation_connection      = @saved_col_connection */;
/*!40103 SET TIME_ZONE=@OLD_TIME_ZONE */;

/*!40101 SET SQL_MODE=@OLD_SQL_MODE */;
/*!40014 SET FOREIGN_KEY_CHECKS=@OLD_FOREIGN_KEY_CHECKS */;
/*!40014 SET UNIQUE_CHECKS=@OLD_UNIQUE_CHECKS */;
/*!40101 SET CHARACTER_SET_CLIENT=@OLD_CHARACTER_SET_CLIENT */;
/*!40101 SET CHARACTER_SET_RESULTS=@OLD_CHARACTER_SET_RESULTS */;
/*!40101 SET COLLATION_CONNECTION=@OLD_COLLATION_CONNECTION */;
/*!40111 SET SQL_NOTES=@OLD_SQL_NOTES */;

-- Dump completed on 2026-12-08 23:03:37
