# Dt. Muhammed Furkan Pazar — Klinik Web Sitesi

Genel diş hekimliği muayenehanesi için üç dilli (TR / RU / EN), tamamen statik tanıtım ve bilgilendirme sitesi.

> **Önemli:** Bu sitedeki her metin, sağlık hizmetlerinde tanıtım mevzuatına uygun olmak zorundadır.
> Herhangi bir içerik değişikliğinden önce **[docs/COMPLIANCE.md](docs/COMPLIANCE.md)** okunmalıdır.

## Özellikler

- **Üç taranabilir dil adresi:** Türkçe `/`, Русский `/ru/`, English `/en/`. Her sayfa metnin tamamını ilk HTML cevabında taşır; `hreflang`, canonical ve çok dilli sitemap ile ilişkilendirilir.
- **Tek içerik kaynağı:** Metinler `locales/*.json` dosyalarında tutulur. `scripts/generate_site.py` statik dil sayfalarını ve yapılandırılmış veriyi üretir.
- **Randevu formu yok:** İletişim, sabit (floating) WhatsApp ve Telegram butonları üzerinden (`wa.me` / `t.me`).
- **Tamamen statik:** Backend yok, form submit yok, harici JS bağımlılığı yok. GitHub Pages'te barındırılır.
- **Mobil öncelikli:** Tasarım önce dar ekran için yazılmıştır.

## Proje Yapısı

```
├── index.html          # Türkçe çıktı + ortak yapısal şablon
├── ru/index.html       # Üretilmiş Rusça sayfa
├── en/index.html       # Üretilmiş İngilizce sayfa
├── css/
│   └── style.css       # Tasarım sistemi (design tokens) + tüm stiller
├── js/
│   └── ui.js           # Mobil menü ve küçük arayüz davranışları
├── locales/
│   ├── tr.json         # Türkçe metinler
│   ├── ru.json         # Rusça metinler
│   └── en.json         # İngilizce metinler
├── assets/             # Logo (SVG), favicon, ikonlar
├── scripts/
│   ├── check_locales.py # Dil anahtarı eşitlik kontrolü
│   └── generate_site.py # Statik dil sayfası + sitemap üretimi
└── docs/
    ├── PLAN.md         # Faz planı ve durum
    ├── COMPLIANCE.md   # ⚠ Mevzuat uyum rehberi — içerik yazmadan önce OKU
    └── DEPLOYMENT.md   # GitHub Pages + Cloudflare domain kurulumu
```

## Yerelde Çalıştırma

Kök bağlantıları doğru çözümlemek için küçük bir yerel sunucu kullanın:

```
python -m http.server 8000
# http://localhost:8000
```

## İçerik Güncelleme

1. Metin değişikliği → yalnızca `locales/` altındaki üç JSON dosyasını düzenle (üçü birden!).
2. Yeni metnin [docs/COMPLIANCE.md](docs/COMPLIANCE.md) kurallarıyla çelişmediğini doğrula.
3. `python scripts/check_locales.py` çalıştır.
4. `python scripts/generate_site.py` ile dil sayfalarını, yapılandırılmış veriyi, footer tarihini ve sitemap'i üret.
5. `python scripts/generate_site.py --check` ile üretilmiş dosyaların güncel olduğunu doğrula.

## İletişim Kanalları

- WhatsApp / Telegram: `wa.me/905550514455` ve `t.me/+905550514455` (`index.html` içinde ikişer yerde: iletişim bölümü + floating butonlar)
- İçerik sorumlusu e-postası: `info@mfurkanpazar.com` (footer; Cloudflare Email Routing → pazarmf@gmail.com)
- Google işletme kaydı: https://maps.app.goo.gl/Kw6MkW7ue3kJLfRP6 (harita linki + JSON-LD `hasMap`)

Numara/e-posta değişirse yukarıdaki yerlerin tümü ve `js/ui.js` içindeki JSON-LD güncellenmelidir.
