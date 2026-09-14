# Klinik Web Sitesi — Ajan Talimatları

Statik, üç dilli (TR/RU/EN) diş hekimi muayenehane sitesi. Vanilla HTML/CSS/JS; framework, sunucu tarafı çalışma ve harici JS bağımlılığı YOK. Dil sayfaları yayın öncesinde yerel Python aracıyla üretilir ve repoya kaydedilir.

## ⚠ Önce oku
Sitedeki her metin sağlıkta tanıtım mevzuatına tabidir. **İçerik yazmadan/değiştirmeden önce [docs/COMPLIANCE.md](docs/COMPLIANCE.md) oku ve kurallarına uy.** Özellikle: hasta yorumu yok, övgü/üstünlük sıfatı yok, fiyat/kampanya yok, sonuç vaadi yok, unvan yalnızca "Dt. / Diş Hekimi".

## Kurallar
- Yazılan metinlerin tek kaynağı `locales/tr.json`, `locales/ru.json`, `locales/en.json` dosyalarıdır. Üç dosya her zaman aynı anahtar setine sahip olmalı. `index.html`, `ru/index.html` ve `en/index.html` içindeki karşılıklar üretilmiş çıktıdır; doğrudan düzenlenmez.
- Sayfa yapısı/tasarım dilden bağımsız sabittir. Kök `index.html` aynı zamanda yapısal şablondur; dil değişimi taranabilir `/`, `/ru/`, `/en/` bağlantılarıyla yapılır.
- Randevu/iletişim formu ekleme — iletişim yalnızca floating WhatsApp/Telegram butonları ve telefon.
- Analitik, çerez, izleme scripti ekleme.
- Metin veya sayfa yapısı değişince `python scripts/generate_site.py` çalıştır; araç üç dil sayfasını, yapılandırılmış veriyi, footer tarihini ve sitemap'i günceller. Ardından `--check` ile doğrula.
- Mobil öncelikli: yeni CSS önce dar ekran için yazılır, genişletmeler `min-width` media query ile.
- Faz durumu [docs/PLAN.md](docs/PLAN.md) içinde işaretlenir; anlamlı iş = ayrı commit.
