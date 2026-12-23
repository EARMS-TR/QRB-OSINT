
import os
import re
import ssl
import socket
import ipaddress
import requests
import phonenumbers
import dns.resolver

from datetime import datetime
from urllib.parse import urlparse
from phonenumbers import carrier, geocoder, timezone
from phonenumbers import PhoneNumberFormat, PhoneNumberType


# =====================================================
# QRB OSINT v1.0
# Developer: Emin İbrahimoğlu
# =====================================================

KIRMIZI = "\033[91m"
YESIL = "\033[92m"
SARI = "\033[93m"
MAVI = "\033[94m"
CYAN = "\033[96m"
BEYAZ = "\033[97m"
RESET = "\033[0m"

TIMEOUT = 10
GECMIS = []

HEADERS = {
    "User-Agent": "QRB-OSINT/3.0"
}


def temizle():
    os.system("cls" if os.name == "nt" else "clear")


def baslik():
    print(CYAN + r"""
  ██████╗  ██████╗  ██████╗
 ██╔═══██╗██╔══██╗██╔══██╗
 ██║   ██║██████╔╝██████╔╝
 ██║▄▄ ██║██╔══██╗██╔══██╗
 ╚█████╔╝ ██║  ██║██████╔╝
  ╚══▀▀╝  ╚═╝  ╚═╝╚═════╝

          QRB OSINT
       EMİN İBRAHİMOĞLU
""" + RESET)


def bolum(baslik):
    print("\n" + CYAN + "=" * 55)
    print(baslik)
    print("=" * 55 + RESET)


def yaz(etiket, deger):
    if deger is None or deger == "":
        deger = "Bulunamadı"

    print(
        YESIL + "[+]" + RESET,
        BEYAZ + str(etiket) + RESET,
        ":",
        SARI + str(deger) + RESET
    )


def hata(mesaj):
    print(KIRMIZI + "[-] " + str(mesaj) + RESET)


def kaydet_gecmis(tur, hedef, durum="Tamamlandı"):
    GECMIS.append({
        "tur": tur,
        "hedef": hedef,
        "durum": durum,
        "tarih": datetime.now().strftime("%d.%m.%Y %H:%M:%S")
    })

    if len(GECMIS) > 20:
        GECMIS.pop(0)


def istek(url):
    try:
        return requests.get(
            url,
            headers=HEADERS,
            timeout=TIMEOUT,
            allow_redirects=True
        )
    except requests.RequestException:
        return None



def telefon_turu(tur):

    turler = {
        PhoneNumberType.MOBILE: "Mobil",
        PhoneNumberType.FIXED_LINE: "Sabit Hat",
        PhoneNumberType.FIXED_LINE_OR_MOBILE: "Sabit / Mobil",
        PhoneNumberType.TOLL_FREE: "Ücretsiz Hat",
        PhoneNumberType.PREMIUM_RATE: "Premium Hat",
        PhoneNumberType.SHARED_COST: "Paylaşımlı Hat",
        PhoneNumberType.VOIP: "VoIP",
        PhoneNumberType.PERSONAL_NUMBER: "Kişisel Numara",
        PhoneNumberType.PAGER: "Pager",
        PhoneNumberType.UAN: "Kurumsal Numara",
        PhoneNumberType.VOICEMAIL: "Sesli Mesaj",
        PhoneNumberType.UNKNOWN: "Bilinmiyor"
    }

    return turler.get(tur, "Bilinmiyor")


def phone_osint():

    bolum("PHONE OSINT")

    giris = input("Telefon numarası(+90): ").strip()

    if not giris:
        hata("Numara girilmedi.")
        return

    try:

        if giris.startswith("+"):
            phone = phonenumbers.parse(giris, None)
        else:
            phone = phonenumbers.parse(giris, "TR")

        if not phonenumbers.is_possible_number(phone):
            hata("Numara biçimi mümkün görünmüyor.")
            return

        operator = carrier.name_for_number(phone, "tr")
        operator_en = carrier.name_for_number(phone, "en")

        ulke = geocoder.country_name_for_number(phone, "tr")
        bolge = geocoder.description_for_number(phone, "tr")

        saat_dilimleri = timezone.time_zones_for_number(phone)

        bilgiler = {
            "Uluslararası Format": phonenumbers.format_number(
                phone, PhoneNumberFormat.INTERNATIONAL
            ),
            "Ulusal Format": phonenumbers.format_number(
                phone, PhoneNumberFormat.NATIONAL
            ),
            "E164": phonenumbers.format_number(
                phone, PhoneNumberFormat.E164
            ),
            "Ülke Kodu": "+" + str(phone.country_code),
            "Ülke": ulke,
            "Bölge": bolge,
            "Geçerli Numara": phonenumbers.is_valid_number(phone),
            "Numara Türü": telefon_turu(
                phonenumbers.number_type(phone)
            ),
            "Operatör Metadata": operator or "Bulunamadı",
            "Operatör İngilizce": operator_en or "Bulunamadı",
            "Saat Dilimleri": list(saat_dilimleri),
            "Güncel Operatör": "Doğrulanamadı",
            "Taşıma Durumu": "Veri kaynağı gerektirir"
        }

        for key, value in bilgiler.items():
            yaz(key, value)

        print(
            SARI +
            "\n[!] Operatör bilgisi güncel operatörü garanti etmez."
            + RESET
        )

        kaydet_gecmis("PHONE", giris)

    except phonenumbers.NumberParseException as e:
        hata("Numara çözümlenemedi: " + str(e))



def ip_analiz(ip_text):

    try:
        ip = ipaddress.ip_address(ip_text)
    except ValueError:
        hata("Geçersiz IP adresi.")
        return

    bolum("IP TEMEL ANALİZİ")

    yaz("IP Adresi", ip)
    yaz("IP Sürümü", "IPv4" if ip.version == 4 else "IPv6")
    yaz("Public IP", ip.is_global)
    yaz("Private IP", ip.is_private)
    yaz("Loopback", ip.is_loopback)
    yaz("Multicast", ip.is_multicast)
    yaz("Reserved", ip.is_reserved)

    try:
        hostname = socket.gethostbyaddr(str(ip))[0]
    except (socket.herror, socket.gaierror, OSError):
        hostname = "Bulunamadı"

    yaz("Reverse DNS", hostname)

    if not ip.is_global:
        yaz("GeoIP", "Public olmayan IP için sorgulanmadı")
        return

    bolum("IP KONUM VE AĞ ANALİZİ")

    response = istek("https://ipwho.is/" + str(ip))

    if response is None:
        hata("GeoIP servisine ulaşılamadı.")
        return

    try:
        data = response.json()

        if not data.get("success"):
            hata(data.get("message", "IP bilgisi alınamadı."))
            return

        connection = data.get("connection") or {}
        timezone_data = data.get("timezone") or {}

        bilgiler = {
            "Ülke": data.get("country"),
            "Ülke Kodu": data.get("country_code"),
            "Kıta": data.get("continent"),
            "Bölge": data.get("region"),
            "Şehir": data.get("city"),
            "Posta Kodu": data.get("postal"),
            "Enlem": data.get("latitude"),
            "Boylam": data.get("longitude"),
            "Saat Dilimi": timezone_data.get("id"),
            "UTC": timezone_data.get("utc"),
            "ISP": connection.get("isp"),
            "Organizasyon": connection.get("org"),
            "ASN": connection.get("asn"),
            "Ağ Domaini": connection.get("domain")
        }

        for key, value in bilgiler.items():
            yaz(key, value)

        print(
            SARI +
            "\n[!] IP konumu yaklaşık coğrafi bilgidir."
            + RESET
        )

    except (ValueError, TypeError):
        hata("IP servis yanıtı çözümlenemedi.")


# =====================================================
# DOMAIN TEMİZLEME
# =====================================================

def domain_temizle(giris):

    if "://" not in giris:
        giris = "https://" + giris

    parsed = urlparse(giris)

    domain = parsed.hostname

    if not domain:
        raise ValueError("Domain çözümlenemedi.")

    try:
        domain = domain.encode("idna").decode("ascii").lower()
    except UnicodeError:
        raise ValueError("Domain biçimi geçersiz.")

    if len(domain) > 253:
        raise ValueError("Domain çok uzun.")

    if domain == "localhost":
        raise ValueError("Yerel adresler desteklenmiyor.")

    if not re.fullmatch(
        r"(?=.{1,253}$)(?:[a-z0-9](?:[a-z0-9-]{0,61}[a-z0-9])?\.)+[a-z]{2,63}",
        domain
    ):
        raise ValueError("Geçersiz domain biçimi.")

    return domain


# =====================================================
# DOMAIN DNS ANALİZİ
# =====================================================

def dns_analizi(domain):

    kayitlar = {}

    for record_type in [
        "A", "AAAA", "MX", "NS", "TXT", "CNAME", "SOA", "CAA"
    ]:

        try:
            cevap = dns.resolver.resolve(
                domain,
                record_type,
                lifetime=TIMEOUT
            )

            kayitlar[record_type] = [
                str(item) for item in cevap
            ]

        except Exception:
            kayitlar[record_type] = []

    return kayitlar


def ssl_analizi(domain):

    bilgiler = {}

    context = ssl.create_default_context()

    try:

        with socket.create_connection(
            (domain, 443),
            timeout=TIMEOUT
        ) as sock:

            with context.wrap_socket(
                sock,
                server_hostname=domain
            ) as tls:

                cert = tls.getpeercert()

                bilgiler = {
                    "TLS Sürümü": tls.version(),
                    "Cipher": tls.cipher()[0],
                    "Sertifika Başlangıcı": cert.get("notBefore"),
                    "Sertifika Bitişi": cert.get("notAfter"),
                    "Sertifika Sahibi": cert.get("subject"),
                    "Sertifika Veren": cert.get("issuer"),
                    "SAN": [
                        value
                        for kind, value in cert.get(
                            "subjectAltName", []
                        )
                        if kind == "DNS"
                    ][:30]
                }

    except Exception as e:
        bilgiler["SSL Durumu"] = str(e)

    return bilgiler



def http_analizi(domain):

    for scheme in ["https", "http"]:

        url = scheme + "://" + domain

        response = istek(url)

        if response is None:
            continue

        guvenlik_basliklari = [
            "Strict-Transport-Security",
            "Content-Security-Policy",
            "X-Frame-Options",
            "X-Content-Type-Options",
            "Referrer-Policy"
        ]

        return {
            "İlk URL": url,
            "HTTP Durumu": response.status_code,
            "Son URL": response.url,
            "Yönlendirme": bool(response.history),
            "Sunucu": response.headers.get("Server"),
            "Content-Type": response.headers.get("Content-Type"),
            "Güvenlik Başlıkları": {
                key: response.headers.get(key, "Bulunamadı")
                for key in guvenlik_basliklari
            }
        }

    return {"HTTP Durumu": "Siteye erişilemedi"}


def domain_osint(domain):

    bolum("DOMAIN ANALİZİ")

    yaz("Domain", domain)

    dns_data = dns_analizi(domain)

    bolum("DNS KAYITLARI")

    for key, value in dns_data.items():
        yaz(key, value if value else "Bulunamadı")

    # Domain'in çözümlendiği IP adreslerini al
    ip_listesi = []

    for record_type in ["A", "AAAA"]:
        for value in dns_data.get(record_type, []):
            if value not in ip_listesi:
                ip_listesi.append(value)

    if not ip_listesi:
        try:
            results = socket.getaddrinfo(
                domain, None, type=socket.SOCK_STREAM
            )

            for item in results:
                ip_value = item[4][0]

                if ip_value not in ip_listesi:
                    ip_listesi.append(ip_value)

        except socket.gaierror:
            pass

    bolum("DOMAIN IP ADRESLERİ")

    if ip_listesi:

        for ip in ip_listesi:
            yaz("IP", ip)

        # Her çözümlenen IP için IP OSINT bilgileri
        for ip in ip_listesi:
            print("\n" + MAVI + "[*] IP analiz ediliyor: " + ip + RESET)
            ip_analiz(ip)

    else:
        hata("Domain için IP adresi bulunamadı.")

    bolum("SSL / TLS ANALİZİ")

    ssl_data = ssl_analizi(domain)

    for key, value in ssl_data.items():
        yaz(key, value)

    bolum("HTTP ANALİZİ")

    http_data = http_analizi(domain)

    for key, value in http_data.items():

        if isinstance(value, dict):
            print("\n" + MAVI + key + RESET)

            for alt_key, alt_value in value.items():
                yaz(alt_key, alt_value)

        else:
            yaz(key, value)

    kaydet_gecmis("DOMAIN", domain)



def ip_domain_analyzer():

    bolum("IP / DOMAIN ANALYZER")

    print("IP adresi veya domain girin.")
    print(SARI + "Örnek IP: 8.8.8.8" + RESET)
    print(SARI + "Örnek Domain: google.com" + RESET)
    print(SARI + "Örnek URL: https://example.com" + RESET)

    giris = input("\nHedef: ").strip()

    if not giris:
        hata("Hedef girilmedi.")
        return

    # Önce IP olup olmadığını kontrol et

    try:
        ip = ipaddress.ip_address(giris)
        ip_analiz(str(ip))
        kaydet_gecmis("IP", str(ip))
        return

    except ValueError:
        pass



    try:
        domain = domain_temizle(giris)

        domain_osint(domain)

    except ValueError as e:
        hata(str(e))



def kontrol_paneli():

    bolum("HAKKINDA BÖLMÜ")


    print(CYAN + "\nSON ANALİZLER" + RESET)

    if not GECMIS:
        print(SARI + "Henüz analiz yapılmadı." + RESET)

    else:
        for i, item in enumerate(reversed(GECMIS), 1):
            print(
                f"{i}. [{item['tur']}] "
                f"{item['hedef']} | {item['tarih']}"
            )

    print(CYAN + "\nPROGRAM BİLGİLERİ" + RESET)
    print("Program   : QRB OSINT")
    print("Sürüm     : 1.0")
    print("Geliştirici: Emin İbrahimoğlu")
    print("Açıklama  : OSINT PROGRAMI")
    print("Çıktı     : Terminal")
    




def ana_menu():

    while True:

        temizle()
        baslik()

        print(YESIL + "[1]" + RESET, "PHONE OSINT")
        print(YESIL + "[2]" + RESET, "IP / DOMAIN ANALİZ")

        print(MAVI + "[3]" + RESET, "HAKKINDA")
        print(KIRMIZI + "[0]" + RESET, "ÇIKIŞ")

        secim = input("\nQRB > ").strip()

        if secim == "1":

            temizle()
            baslik()
            phone_osint()
            input("\nAna menüye dönmek için Enter...")

        elif secim == "2":

            temizle()
            baslik()
            ip_domain_analyzer()
            input("\nAna menüye dönmek için Enter...")

        elif secim == "3":

            temizle()
            baslik()
            kontrol_paneli()
            input("\nAna menüye dönmek için Enter...")

        elif secim == "0":

            print(
                YESIL +
                "\nQRB OSINT kapatılıyor..." +
                RESET
            )
            break

        else:

            hata("Geçersiz seçim!")
            input("\nDevam etmek için Enter...")



if __name__ == "__main__":

    try:
        ana_menu()

    except KeyboardInterrupt:
        print("\n" + SARI + "Program kapatıldı." + RESET)

    except Exception as e:
        hata("Program hatası: " + str(e))
		