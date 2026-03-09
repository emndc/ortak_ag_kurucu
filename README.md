# Ortak Ag Kurucu

Windows 11 icin mini NAS / ortak klasor yonetim paneli.
Bu cozum internet gerektirmez, yalnizca yerel ag (LAN) icin tasarlanmistir.

## Description

Ana bilgisayarda klasor paylasimi, yerel ag IP yonetimi ve kullanici yetkilerini tek panelden yonetmek icin gelistirilmis, internetsiz LAN odakli bir arac.

## Ozellikler

- Panelden paylasim adi degistirme
- Panelden IP, subnet ve ag adaptor adi degistirme
- Ilk acilista ve sonraki acilislarda ayarlari otomatik uygulamama
- Klasor paylastirma
- Kullanici bazli yetki verme (READ, CHANGE, FULL)
- Panel girisi (sifre korumali)
- Sifre hash saklama (duz metin sifre tutulmaz)
- Giris deneme limiti (brute-force koruma)
- CSRF korumasi
- Durum ve hata mesajlarini panelde gosterme
- Dosya logu: logs/ortak_ag.log
- Veritabani kaydi (audit): ortak_ag.db
- Moduler kod yapisi (main.py kucuk giris dosyasi)

## Gereksinim

- Windows 11
- Python 3.10+
- Programin Yonetici olarak calistirilmasi

## Calistirma

1. Paketleri kur:

	py -m pip install -r requirements.txt

2. Uygulamayi Yonetici yetkisiyle baslat:

	py main.py

3. Tarayicidan panel acilir:

	http://localhost:5000

## Panel Kullanimi

1. Ilk giris sifresi: admin123
2. Ilk giristen sonra Panel Sifresi Degistir bolumunden sifreyi degistir.
3. Ag ve Paylasim Ayarlari kartindan paylasim adi, IP, subnet ve adaptor ayarlarini gir.
4. Sadece Kaydet: ayarlari kaydeder, ag ayarini degistirmez.
5. Kaydet ve Agi Uygula: netsh ile ag ayarlarini uygular.
6. Klasor Paylas kartina klasor yolu yazip paylastir.
7. Kullanici Yetkisi kartindan yetki ver.

## Baslangic Davranisi

- Program her acilista ayarlar.json dosyasini yukler.
- Program her acilista ag ayarini otomatik degistirmez.
- Ag degisikligi sadece panelde "Kaydet ve Agi Uygula" ile olur.
- Boylece tekrar tekrar acip kapatmada zorunlu ag reseti olmaz.
- Varsayilan IP: 192.168.2.10 (modem 192.168.2.1 ve DHCP 100-200 araligina uygun)
- DHCP cakisma korumasi: 192.168.2.100-200 araliginda IP secimi engellenir.

Ayarlar ayarlar.json dosyasina kaydedilir ve yeniden baslatmada yuklenir.

## Proje Yapisi

- main.py: sadece uygulama giris noktasi
- app_core/webapp.py: Flask route ve panel akis mantigi
- app_core/network_ops.py: netsh, paylasim ve ag isleri
- app_core/settings_store.py: ayar yukleme/kaydetme
- app_core/audit.py: log + sqlite audit kaydi
- app_core/templates.py: HTML sabitleri

## EXE Olusturma

1. Windows terminalde proje klasorune gir.
2. Asagidaki dosyayi calistir:

	build_exe.bat

3. Cikti:

	dist/OrtakAgKurucu.exe

## Ikon ve Logo

- Web panel logosu: assets/logo.svg
- EXE ikonunu ozellestirmek icin logo.ico dosyasini assets klasorune koy.
  build_exe.bat bu dosyayi otomatik algilar.

## License

MIT License - detaylar icin LICENSE dosyasina bak.