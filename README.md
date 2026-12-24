# QRB OSINT

Terminal tabanlı, Python ile geliştirilmiş temel OSINT/ağ analiz aracıdır. QRB OSINT; telefon numarası biçim ve metadata kontrolü, IP adresi incelemesi ve domain/DNS/SSL-TLS/HTTP başlık analizleri yapar.

> **Sorumlu kullanım:** Bu araç yalnızca size ait olan veya analiz etmek için açık izniniz bulunan numara, IP ve domainler üzerinde kullanılmalıdır. Analiz sonuçları kesin kimlik veya konum tespiti anlamına gelmez. Üçüncü taraf servislerin kullanım koşullarına ve yürürlükteki mevzuata uyun.

## Özellikler

- **Phone OSINT**
  - Numaranın biçim ve geçerlilik kontrolü (`phonenumbers`)
  - Uluslararası/ulusal/E.164 formatları
  - Ülke, bölge, numara türü ve saat dilimi metadata bilgileri
  - Operatör metadata bilgisi (güncel operatörü kesin olarak göstermez)
- **IP analizi**
  - IPv4/IPv6, public/private ve diğer temel adres kontrolleri
  - Reverse DNS
  - `ipwho.is` üzerinden yaklaşık IP/ISP/ağ bilgileri
- **Domain analizi**
  - A, AAAA, MX, NS, TXT, CNAME, SOA ve CAA DNS kayıtları
  - SSL/TLS sertifika bilgileri
  - HTTP yanıtı ve temel güvenlik başlıkları
- Son analizlerin geçici oturum geçmişi

## Gereksinimler

- Python 3.9 veya üzeri önerilir.
- İnternet bağlantısı (IP GeoIP, DNS ve HTTP sorguları için).
- `requests`, `phonenumbers`, `dnspython` Python paketleri.

## Kurulum

### Windows

1. Python'u https://www.python.org/downloads/ adresinden indirin.
2. Kurulum sırasında **Add Python to PATH** seçeneğini işaretleyin.
3. PowerShell veya CMD açın ve proje klasörüne girin:

```powershell
cd qrb_osint
py -m venv .venv
.venv\Scripts\activate
py -m pip install --upgrade pip
py -m pip install -r requirements.txt
py qrb_osint.py
```

Python komutu `py` olarak çalışmıyorsa `python` komutunu deneyin.

### Linux

Debian/Ubuntu/Kali tabanlı sistemlerde:

```bash
sudo apt update
sudo apt install -y python3 python3-venv python3-pip
cd qrb_osint
python3 -m venv .venv
source .venv/bin/activate
python -m pip install --upgrade pip
python -m pip install -r requirements.txt
python qrb_osint.py
```

Diğer dağıtımlarda Python 3 ve pip paketlerini dağıtımınızın paket yöneticisiyle kurun.

### Termux (Android)

Termux'u güvenilir/resmî dağıtım kanalından kurun. Termux içinde:

```bash
pkg update && pkg upgrade -y
pkg install -y python git
git clone https://github.com/EARMS-TR/QRB-OSINT.git
cd QRB-OSINT
python -m pip install --upgrade pip
python -m pip install -r requirements.txt
python qrb.py
```

`KULLANICI_ADINIZ` ve `REPO_ADINIZ` alanlarını GitHub kullanıcı adınız ve depo adınızla değiştirin. Depoyu henüz GitHub'a yüklemediyseniz `git clone` yerine proje klasörünü Termux'a aktarabilirsiniz.

## Telefon numarası sorgulama ve güncel operatör

Program telefon numarası alanında iki giriş biçimini kabul eder:

- Türkiye numarası için ulusal biçim: `5XXXXXXXXX` (ör. `5XXXXXXXXX` — kendi test numaranızı girin)
- Uluslararası biçim: `+905XXXXXXXXX`

**BTK/e-Devlet üzerinden güncel operatörü kontrol etmek için** şu resmî hizmeti kullanabilirsiniz:

https://www.turkiye.gov.tr/btk-numara-tasima

Bu sayfadaki numara alanına Türkiye mobil numarasını **başındaki `+90` olmadan**, `5XXXXXXXXX` biçiminde girin. Örneğin numara `+90 5XX XXX XX XX` biçimindeyse sorgu alanına `5XXXXXXXXX` yazılır.

Programdaki `phonenumbers` kütüphanesinin operatör metadata sonucu, numaranın ilk tahsis edildiği operatörü yansıtabilir; numara başka operatöre taşınmış olabilir. Bu nedenle program **güncel operatörü doğruladığını iddia etmez**. Güncel operatör için BTK/e-Devlet hizmetindeki sonucu esas alın. Program bu resmî sayfaya otomatik sorgu göndermez; kullanıcıyı manuel sorgulamaya yönlendirir.

## Kullanım

Programı başlatın:

```bash
python qrb_osint.py
```

Menüden:
1. `PHONE OSINT` — telefon numarası metadata/biçim analizi
2. `IP / DOMAIN ANALİZ` — IP veya domain analizi
3. `HAKKINDA` — program ve oturum geçmişi
0. Çıkış

Windows'ta `python` yerine `py`, Linux/Termux'ta `python3` gerekebilir.

## Sınırlamalar ve gizlilik

- IP konum bilgisi yaklaşık tahmindir; VPN, proxy, mobil ağ ve ISP yönlendirmeleri sonucu etkileyebilir.
- Telefon numarası metadata bilgileri abone sahibini, kişinin kimliğini veya kesin konumunu göstermez.
- Güncel operatör bilgisi program tarafından doğrulanmaz; BTK/e-Devlet üzerinden kontrol edilmelidir.
- DNS, IP ve HTTP analizleri internet üzerinden üçüncü taraf sistemlere istek gönderebilir. IP GeoIP sorgusunda hedef IP, `ipwho.is` servisine iletilir.
- Bu sürüm analiz geçmişini yalnızca program çalıştığı sürece bellekte tutar.
- Program güvenlik açığı tarayıcısı veya penetrasyon testi aracı değildir.

### QRB OSINT Ana Menü

![QRB OSINT Menü](Qrb-Menü.jpg)

## Proje yapısı

```text
qrb_osint/
├── qrb_osint.py
├── requirements.txt
├── README.md
├── LICENSE
├── .gitignore
├── install_windows.bat
└── install_linux_termux.sh
```

## Katkı

Hata bildirimleri ve geliştirme önerileri için GitHub Issues bölümünü kullanabilirsiniz. Pull Request göndermeden önce değişikliklerinizi test edin.

## Lisans

Bu proje MIT Lisansı ile yayımlanmıştır. Ayrıntılar için `LICENSE` dosyasına bakın.
