# Maheza Novrayuda — AI, Data Engineering & Computer Vision Portfolio

![Django](https://img.shields.io/badge/Django-5.0+-092E20?style=flat&logo=django)
![Tailwind CSS v4](https://img.shields.io/badge/Tailwind_CSS-v4-38B2AC?style=flat&logo=tailwind-css&logoColor=white)
![PostgreSQL](https://img.shields.io/badge/PostgreSQL-Neon-336791?style=flat&logo=postgresql&logoColor=white)
![Vercel](https://img.shields.io/badge/Deployed_on-Vercel-000000?style=flat&logo=vercel&logoColor=white)

Portofolio profesional milik **Maheza Novrayuda** (*Research Assistant di LPPM UPI YPTK Padang · AI & Data Engineer*) yang dirancang mengikuti standar industri untuk performa edge serverless, keamanan OWASP, arsitektur backend bersih, dan aksesibilitas **WCAG 2.1 AA**.

Live Production URL: **[https://portofolio-maheza-novrayuda.vercel.app](https://portofolio-maheza-novrayuda.vercel.app)**

---

## Arsitektur & Fitur Utama

### 1. Vercel Edge Caching & Fast First Paint
- **Decoupled Lazy CSRF (`/api/v1/csrf/`)**: Halaman publik (`/`, `/projects/<slug>/`) bebas dari `Set-Cookie` dan `Vary: Cookie`, sehingga dapat di-cache oleh Vercel Edge CDN (`Cache-Control: public, max-age=300, s-maxage=3600, stale-while-revalidate=86400`).
- **Single-Pass Query Selectors + Signal Cache Invalidation**: `portfolio/selectors.py` dan `portfolio/signals.py` memangkas query SQL berulang dan melakukan invalidasi otomatis saat konten berubah di Django Admin.
- **WhiteNoise Static Compression**: Aset CSS/JS dikompresi oleh WhiteNoise (`CompressedStaticFilesStorage` + `WHITENOISE_USE_FINDERS`) dengan `Cache-Control` 24 jam untuk Edge CDN.
- **Zero-Blocking Animations**: Mengganti CDN eksternal AOS dengan transisi CSS ringan + `IntersectionObserver` (`prefers-reduced-motion` compliant) di `static/js/portfolio.js`.

### 2. Security & OWASP Hardening
- **Strict HTTP Security Headers**: `Content-Security-Policy` (tanpa `'unsafe-inline'` pada `script-src` publik), `Permissions-Policy`, `HSTS`, `X-Frame-Options: DENY`, `X-Content-Type-Options: nosniff`, dan `Referrer-Policy: same-origin`.
- **Serverless-Safe Rate Limiting**: Pembatasan laju pengiriman form kontak (`5/h`) menggunakan parsing IP `X-Forwarded-For` yang aman dan respons **RFC 7807 `429 Too Many Requests`**.
- **Boundary & Upload Validation**: Validasi ukuran file upload, larangan file `.svg` mentah di `Skill.icon`, proteksi honeypot, dan batas panjang karakter pada `ContactForm`.

### 3. Clean Backend, Publications & Versioned REST API (RFC 7807)
- Pemisahan tanggung jawab melalui `portfolio/selectors.py`, `portfolio/services/`, dan `portfolio/api.py`.
- Model `Publication` terintegrasi untuk publikasi peer-reviewed (*Jurnal KomtekInfo*, terindeks SINTA 3 & Crossref DOI) lengkap dengan JSON-LD `ScholarlyArticle`.
- Routing kanonik `/projects/<slug:slug>/` dengan redirect `301` dari URL lama `/projects/<int:pk>/`.
- Endpoint API publik:
  - `GET /api/v1/health/` — Healthcheck aplikasi & konektivitas database
  - `GET /api/v1/csrf/` — Lazy CSRF token endpoint
  - `GET /api/v1/profile/` — Ringkasan profil publik & statistik
  - `GET /api/v1/projects/` — Filter (`?featured=`, `?category=`, `?q=`) & pagination (`?limit=`, `?offset=`)
  - `GET /api/v1/projects/<slug>/` — Detail proyek JSON
  - `GET /api/v1/publications/` — Daftar publikasi ilmiah terverifikasi

---

## Menjalankan di Lokal

1. **Clone & masuk ke direktori:**
   ```bash
   git clone https://github.com/MAHEZANOVRAYUDA/portofolio-maheza-novrayuda.git
   cd portofolio-maheza-novrayuda
   ```

2. **Install dependencies Python & Node (Tailwind v4):**
   ```bash
   python -m venv .venv
   # Windows: .venv\Scripts\activate
   pip install -r requirements.txt
   npm ci --omit=dev
   npm run build:css
   ```

3. **Konfigurasi `.env`** (lihat `.env.example`), lalu jalankan migrasi & seed data idempoten:
   ```bash
   python manage.py migrate
   python manage.py seed_profile
   ```

4. **Jalankan pengujian & server lokal:**
   ```bash
   python manage.py test
   python manage.py runserver
   ```

---

## Notifikasi Email Form Kontak (Django Admin + Email Pribadi)

Setiap pesan dari formulir kontak otomatis tersimpan di Django Admin (`ContactMessage`) **dan** dikirim ke email pribadi Anda (`CONTACT_NOTIFY_EMAIL` / `Profile.email`) menggunakan HTML + plain-text dengan header `Reply-To` pengirim.

Untuk mengaktifkan pengiriman email nyata di **Vercel** (Settings → Environment Variables) menggunakan **Gmail App Password** gratis:
1. Aktifkan *2-Step Verification* pada akun Google Anda, lalu buat **App Password** 16 karakter di [myaccount.google.com/apppasswords](https://myaccount.google.com/apppasswords).
2. Tambahkan variabel berikut di Vercel Dashboard (lalu *Redeploy*):
   - `EMAIL_HOST=smtp.gmail.com`
   - `EMAIL_PORT=587`
   - `EMAIL_USE_TLS=True`
   - `EMAIL_HOST_USER=mahezanovrayuda@gmail.com`
   - `EMAIL_HOST_PASSWORD=<16-karakter-app-password>`
   - `DEFAULT_FROM_EMAIL=mahezanovrayuda@gmail.com`
   - `CONTACT_NOTIFY_EMAIL=mahezanovrayuda@gmail.com`

