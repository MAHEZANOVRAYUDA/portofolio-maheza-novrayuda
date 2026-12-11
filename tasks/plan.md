# Implementation Plan: Audit Menyeluruh & Industrial-Grade Upgrade Portofolio Maheza Novrayuda

## Overview

Rencana ini disusun berdasarkan audit menyeluruh (*Read-Only Mode*) terhadap arsitektur, keamanan, performa, UI/UX, backend, database, deployment Vercel, serta sinkronisasi konten GitHub dan publikasi ilmiah.

**Skor Kesiapan Awal:** **57 / 100 (Early Production / Pre-Industrial Grade)**  
**Target Setelah Eksekusi:** **92+ / 100 (Production-Ready Industrial Standard)**

---

## Ringkasan Diagnosis Masalah Utama: Mengapa Load Pertama Sangat Lambat (`7.200s`)?

Pengukuran langsung pada endpoint live (`https://portofolio-maheza-novrayuda.vercel.app`) dan profiling lokal menunjukkan **4 akar masalah utama**:

1. **Vercel Edge CDN Selalu Cache MISS (`x-vercel-cache: MISS`, `7.200s` & `5.607s`)**:
   - `templates/home.html` merender `{% csrf_token %}` secara langsung di halaman publik.
   - Akibatnya `CsrfViewMiddleware` menyuntikkan header `Vary: Cookie` dan `Set-Cookie: csrftoken=...` pada setiap request `GET /`.
   - Vercel Edge Network **tidak pernah men-cache** respons yang memiliki `Set-Cookie` atau `Vary: Cookie`, sehingga setiap pengunjung pertama selalu memicu *cold start* Python serverless function (`django.setup()` ~0.7s) + *cold start* Neon PostgreSQL.
2. **13 Query SQL Sekuensial + Neon Scale-to-Zero + `conn_max_age=0`**:
   - `get_common_portfolio_context()` di `portfolio/views.py` mengeksekusi **13 query SQL** per request (termasuk 4 query `SELECT COUNT(*)` redundan dan evaluasi queryset ganda dari `HomeView.get_queryset()`).
   - Dengan `conn_max_age=0`, setiap request membuat koneksi TLS baru ke Neon Postgres (`~31ms/query` saat warm, beberapa detik saat Neon bangun dari *auto-suspend*).
3. **Render-Blocking Assets & HTML Monolitik (`243.8 KB`)**:
   - `base.html` memuat AOS CSS & JS secara sinkron dari `unpkg.com`, sementara `custom.css` menyetel `[data-aos] { pointer-events: none; }` sampai JS selesai dieksekusi, dan `home.html` memberi `data-aos-delay` hingga `1450ms` untuk kartu ke-15.
   - Semua 15+ proyek dimuat sekaligus di DOM dan memicu 15+ request gambar eksternal ke `opengraph.githubassets.com`.
4. **Static Compression & Manifest Belum Aktif**:
   - `config/settings.py` menggunakan `StaticFilesStorage` biasa, bukan `CompressedManifestStaticFilesStorage` (Brotli/Gzip + cache-busting hash).

---

## Architecture Decisions

1. **Edge-Cacheable Public Pages + Decoupled CSRF Endpoint**:
   - Halaman publik (`/`, `/projects/<slug>/`) tidak boleh mengemisi `Set-Cookie` atau `Vary: Cookie`.
   - Form kontak mengambil CSRF token secara *lazy* (saat fokus input / submit pertama) melalui `GET /api/v1/csrf/` yang diberi `@ensure_csrf_cookie` dan `Cache-Control: no-store`.
   - Halaman publik mengirim `Cache-Control: public, s-maxage=3600, stale-while-revalidate=86400` agar Vercel Edge melayani HTML dalam `<100ms`.
2. **Clean Modular Backend (Selector & Service Layer + REST API + RFC 7807)**:
   - Memisahkan query read (`portfolio/selectors.py`) dan business logic (`portfolio/services/`) dari `views.py` dan `models.py`.
   - Menambahkan endpoint JSON `/api/v1/health/`, `/api/v1/csrf/`, `/api/v1/projects/`, `/api/v1/publications/`, `/api/v1/profile/`, `/api/v1/contact/` dengan validasi schema ketat dan standar error **RFC 7807 (`application/problem+json`)**.
3. **Zero-CDN Animation & Lightweight Frontend**:
   - Menghapus ketergantungan eksternal `unpkg.com/aos` dan menggantinya dengan `IntersectionObserver` + CSS transition ringan (`prefers-reduced-motion` compliant), sehingga *First Contentful Paint* tidak pernah terblokir CDN luar.
4. **Slug-Based Project Routing with Backward-Compatible 301 Redirect**:
   - Mengubah canonical URL proyek menjadi `/projects/<slug:slug>/` untuk SEO, sambil mempertahankan `/projects/<int:pk>/` sebagai redirect `301 Permanent` ke slug agar tautan lama tidak mati.
5. **Dedicated `Publication` Model**:
   - Menambahkan model `Publication` untuk publikasi ilmiah terverifikasi (misalnya *Jurnal KomtekInfo* DOI `10.35134/komtekinfo.v10i4.720`) beserta JSON-LD `ScholarlyArticle` schema.

---

## Task List & Phasing

### Phase 1: Performance & Vercel Edge Speed Breakthrough
- [x] **Task 1:** Decouple CSRF Cookie from Public HTML & Enable Vercel Edge Caching (`s-maxage` + `stale-while-revalidate`)
- [x] **Task 2:** Optimize Database Queries (`13 -> <=5` queries), Enable Local/Cache-Aside Layer, & Configure `CompressedManifestStaticFilesStorage`
- [x] **Task 3:** Eliminate Render-Blocking AOS CDN, Optimize Font Loading, & Implement Progressive Project Grid / Image Fallbacks

### Checkpoint 1: Performance & Caching Verification
- [x] Uji header response (`Cache-Control`, tidak ada `Vary: Cookie` / `Set-Cookie` di `GET /`), hitung jumlah query SQL (`9` cold / `0` warm), dan pastikan seluruh test lulus.

### Phase 2: Security & OWASP Hardening
- [x] **Task 4:** Harden HTTP Security Headers (Strict CSP, Permissions-Policy), Fix `target="_blank"` (`rel="noopener noreferrer"`), & Audit `SECRET_KEY` / `ALLOWED_HOSTS`
- [x] **Task 5:** Fix Serverless Rate Limiting (Trusted `X-Forwarded-For` + JSON 429), Harden `ContactForm` Boundary Validation, & Enforce File Upload Size/SVG Safety

### Checkpoint 2: Security Audit Verification
- [x] Jalankan `python manage.py check --deploy` (0 warnings pada mode production) dan test rate-limit / validation / XSS boundary.

### Phase 3: Clean Backend Architecture, Database Schema & RFC 7807 API
- [x] **Task 6:** Introduce `Publication` Model, Add DB Indexes, & Migrate Project Routes to Canonical `<slug>` (with 301 PK fallback)
- [x] **Task 7:** Extract `selectors.py` & `services/` Layer and Build Versioned JSON REST API (`/api/v1/health/`, `projects/`, `publications/`, `profile/`) with RFC 7807 Errors

### Checkpoint 3: Backend & API Contract Verification
- [x] Verifikasi migrasi DB, uji seluruh endpoint REST API + kontrak RFC 7807, dan cek backward-compatibility redirect `/projects/<id>/`.

### Phase 4: GitHub, Publication & LinkedIn Content Synchronization
- [x] **Task 8:** Create Idempotent Sync Pipeline for 6 New Flagship GitHub Projects (Oct–Dec 2026, keeping legacy Sitinjau Lauik per user request) & 2 Verified Scientific Publications (Jurnal KomtekInfo DOIs `10.35134/komtekinfo.v10i4.720` & `10.35134/komtekinfo.v11i3.721`)
- [x] **Task 9:** Synchronize Profile, Experiences, Skills, Certificates & LinkedIn Publications

### Checkpoint 4: Data Integrity & Zero-Hallucination Verification
- [x] Pastikan seluruh data proyek, metrik, tautan live demo Streamlit, dan DOI terverifikasi 100% sesuai sumber asli.

### Phase 5: Craftsman UI/UX, Accessibility (WCAG 2.1 AA) & Frontend Polish
- [x] **Task 10:** Upgrade Design Tokens to Calibrated OKLCH, Fix WCAG 2.1 AA Contrast, `44x44px` Touch Targets, & Tablist ARIA Semantics
- [x] **Task 11:** Add Publications Section, Domain-Based Project Filters + Search + 6 UI States (Empty/Loading/Error/Fallback), & Unify `project_detail.html`

### Checkpoint 5: UI/UX & Accessibility Verification
- [x] Verifikasi HTML semantic, focus rings, keyboard navigation, responsive layout, dan clean console tanpa error JS.

### Phase 6: DevOps, Repo Hygiene & Final Deployment Readiness
- [x] **Task 12:** Fix `templates/robots.txt` Typo, Align Domain Config & `sitemap.xml`, Untrack `staticfiles_build/`, Clean Orphan Scripts, & Update `README.md` + CI Workflow

### Checkpoint 6: Final Production Gate
- [x] Seluruh test suite (38 unit + integration + API + security + UI) lulus 100%, `manage.py check --deploy` lulus, dan Neon PostgreSQL termigrasi + tersinkronisasi.

---

## Risks and Mitigations

| Risk | Impact | Mitigation |
|---|---|---|
| LinkedIn memblokir akses scraping otomatis tanpa login | Med | Tidak mengarang pengalaman/sertifikat baru; konfirmasi ke user untuk item LinkedIn terbaru (jika ada setelah Sept 2026) sebelum eksekusi Task 9. |
| Penghapusan `{% csrf_token %}` dari `home.html` membuat form kontak gagal submit jika JS tidak jalan / token belum terambil | High | Fetch `/api/v1/csrf/` secara otomatis saat `focusin` pada form DAN fallback fetch tepat sebelum `POST` di handler submit. |
| `staticfiles_build/` yang di-untrack mengganggu workflow deploy lokal | Low | Pastikan `build_files.sh` dan `vercel.json` `outputDirectory` tetap menghasilkan `staticfiles_build` secara bersih saat build Vercel. |
| Perubahan URL `/projects/<int:pk>/` ke `/projects/<slug:slug>/` memutus bookmark/index Google lama | Med | Pertahankan route `/projects/<int:pk>/` dengan HTTP `301 Moved Permanently` ke URL slug kanonik. |
| Custom domain `mahezanovrayuda.com` belum resolve DNS saat ini | Med | Jadikan `SITE_URL` / canonical domain dinamis berbasis environment variable dengan fallback ke host aktif (`portofolio-maheza-novrayuda.vercel.app`) agar SEO & `robots.txt` valid sejak hari pertama. |

---

## Open Questions (Konfirmasi User Sebelum Eksekusi)

1. **Update LinkedIn Terbaru:** Karena LinkedIn memblokir akses publik penuh tanpa login, apakah ada pengalaman kerja, sertifikat, penghargaan, atau publikasi baru selain yang sudah tercatat (8 pengalaman hingga Sept 2026 + publikasi *Jurnal KomtekInfo* DOI `10.35134/komtekinfo.v10i4.720`) yang ingin dimasukkan?
2. **Domain Utama:** Saat ini `mahezanovrayuda.com` belum resolve di DNS publik (`portofolio-maheza-novrayuda.vercel.app` yang aktif). Apakah domain tersebut masih dalam proses setup DNS atau sementara menggunakan subdomain Vercel sebagai canonical utama?
3. **Kurasi Proyek (`15 -> 21+`):** Apakah semua 7 proyek terbaru (`aeroguard-galodo`, `AETHER-DC-GreenOps-AI`, `telco-retention-decision-engine`, `apexfin-ai`, `pothole-classification-photometric-robustness`, `Optimasi-Deteksi-Objek-Kecil...`, `Intelligent-Transportation-System-Sitinjau-Lawuik`) ingin ditampilkan bersama 15 proyek lama (dengan 6 proyek flagship di-highlight `Featured`), atau proyek lama yang tumpang-tindih (seperti `Computer-Vision-Sitinjau-Lauik` vs `Intelligent-Transportation-System-Sitinjau-Lawuik`) ingin digabung/diarsipkan?
