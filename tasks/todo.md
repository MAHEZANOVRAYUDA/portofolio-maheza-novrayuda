# Task Checklist: Upgrade Portofolio Maheza Novrayuda

> Status: **Menunggu Review & Persetujuan User** (Plan Mode â€” belum ada modifikasi kode/DB)

---

## Task 1: Decouple CSRF Cookie from Public HTML & Enable Vercel Edge Caching
**Description:** Menghilangkan penyebab utama `x-vercel-cache: MISS` (`7.200s` cold TTFB) dengan memisahkan token CSRF dari HTML halaman publik sehingga `Vary: Cookie` dan `Set-Cookie` tidak lagi dikirim pada `GET /` maupun `GET /projects/<slug>/`, serta mengonfigurasi header `Cache-Control: public, s-maxage=3600, stale-while-revalidate=86400`.
**Acceptance criteria:**
- [x] Endpoint `GET /api/v1/csrf/` mengembalikan JSON `{ "csrfToken": "..." }` dengan `@ensure_csrf_cookie` dan `Cache-Control: no-store`.
- [x] `templates/home.html` tidak lagi merender `{% csrf_token %}` secara langsung; JS form kontak mengambil token secara lazy (`focusin` + pre-submit fallback) melalui `/api/v1/csrf/`.
- [x] `GET /` tidak lagi mengirim header `Vary: Cookie` atau `Set-Cookie` dan menyertakan `s-maxage=3600, stale-while-revalidate=86400`.
**Verification:**
- [x] `python manage.py test` lulus (termasuk test baru verifikasi header response `GET /` dan submission `POST /contact/` dengan CSRF dari `/api/v1/csrf/`).
**Dependencies:** None  
**Files likely touched:** `portfolio/views.py`, `portfolio/urls.py`, `templates/home.html`, `portfolio/tests/test_views.py`  
**Estimated scope:** Medium (4 files)

---

## Task 2: Optimize Database Queries, Caching Layer & Static Compression
**Description:** Memangkas 13 query SQL per request menjadi `<= 5` query dengan menghapus 4 query `COUNT(*)` redundan dan duplikasi `get_queryset()`, menambahkan caching query publik yang terinvalidsi via signal saat admin menyimpan perubahan, dan mengaktifkan `CompressedManifestStaticFilesStorage` (WhiteNoise) + mengoptimalkan `build_files.sh`.
**Acceptance criteria:**
- [x] `get_common_portfolio_context()` tidak lagi melakukan query `.count()` terpisah ataupun query duplikat dari `ListView.get_queryset()`.
- [x] `assertNumQueries` pada `GET /` turun dari 13 menjadi `<= 7` pada cold cache dan `0` query pada warm cache.
- [x] `STORAGES["staticfiles"]["BACKEND"]` menggunakan `whitenoise.storage.CompressedManifestStaticFilesStorage`.
- [x] Signal `post_save`/`post_delete` di `portfolio/signals.py` membersihkan cache portfolio otomatis saat konten diperbarui.
**Verification:**
- [x] `python manage.py collectstatic --noinput` berjalan tanpa error.
- [x] Benchmark lokal menunjukkan penurunan jumlah query SQL dan ukuran aset CSS/JS terkompresi.
**Dependencies:** None  
**Files likely touched:** `config/settings.py`, `portfolio/views.py`, `portfolio/signals.py`, `portfolio/apps.py`, `build_files.sh`  
**Estimated scope:** Medium (5 files)

---

## Task 3: Eliminate Render-Blocking External Assets & Optimize First Paint
**Description:** Menghapus CSS/JS eksternal `unpkg.com/aos` yang memblokir render dan menyembunyikan elemen (`pointer-events: none` + delay hingga `1450ms`), menggantinya dengan animasi reveal CSS + `IntersectionObserver` ringan (`< 1 KB`), mengoptimalkan `font-display: swap` dan `<link rel="preload">`, serta menambahkan fallback SVG lokal untuk proyek tanpa gambar agar tidak bergantung penuh pada 15+ request `opengraph.githubassets.com`.
**Acceptance criteria:**
- [x] Tidak ada referensi ke `unpkg.com/aos` di `templates/base.html` atau `static/css/custom.css`.
- [x] Seluruh section langsung terlihat & interaktif (`opacity: 1`, `pointer-events: auto`) meskipun JS dimatikan atau lambat, serta mendukung `prefers-reduced-motion`.
- [x] Avatar hero (LCP candidate) memiliki `width`, `height`, dan `fetchpriority="high"`; seluruh `<img>` lain memiliki dimensi eksplisit dan fallback `onerror`.
**Verification:**
- [x] Uji render HTML di `TestCase` dan inspeksi DevTools/Lighthouse (FCP & CLS tanpa layout shift).
**Dependencies:** Task 2  
**Files likely touched:** `templates/base.html`, `templates/home.html`, `static/css/custom.css`, `static/js/portfolio.js`  
**Estimated scope:** Medium (4 files)

### Checkpoint 1: After Tasks 1-3
- [x] Seluruh test Django lulus (`python manage.py test`)
- [x] `GET /` tidak mengirim `Set-Cookie` / `Vary: Cookie`
- [x] Query SQL `GET /` <= 7 (cold) / 0 (warm)
- [x] Review hasil benchmark TTFB sebelum lanjut ke Phase 2

---

## Task 4: Harden HTTP Security Headers, Links & Configuration Audit
**Description:** Menambahkan `Content-Security-Policy` (CSP) dan `Permissions-Policy` middleware/headers, memindahkan seluruh inline JS di `base.html` dan `home.html` ke file statis agar CSP bebas dari `'unsafe-inline'`, menambahkan `rel="noopener noreferrer"` pada seluruh `target="_blank"` di `project_detail.html`, serta merapikan `ALLOWED_HOSTS` & `CSRF_TRUSTED_ORIGINS` berbasis env.
**Acceptance criteria:**
- [x] Response menyertakan header `Content-Security-Policy` dan `Permissions-Policy` yang ketat.
- [x] Semua tautan `target="_blank"` di `templates/project_detail.html` memiliki `rel="noopener noreferrer"`.
- [x] `config/settings.py` mengonfigurasi `LOGGING` terstruktur tanpa membocorkan PII atau stack trace ke client (`DEBUG=False`).
**Verification:**
- [x] `python manage.py check --deploy` dengan `DEBUG=False` & secret key valid tidak menghasilkan warning kritikal.
- [x] Unit test memverifikasi keberadaan security headers dan tidak adanya `unsafe-inline` script tag yang gagal CSP.
**Dependencies:** Task 3  
**Files likely touched:** `config/settings.py`, `portfolio/middleware.py`, `templates/project_detail.html`, `templates/base.html`, `portfolio/tests/test_security.py`  
**Estimated scope:** Medium (5 files)

---

## Task 5: Serverless Rate Limiting, Input Boundary Validation & Upload Safety
**Description:** Memperbaiki `django-ratelimit` agar membaca IP klien asli secara aman di belakang proxy Vercel (`X-Forwarded-For` leftmost/trusted), mengembalikan JSON HTTP `429` yang ramah untuk request AJAX saat rate-limit terlampaui, memperketat validasi batas panjang & sanitasi pada `ContactForm`, serta menambahkan validator ukuran file & larangan SVG berisiko pada model upload.
**Acceptance criteria:**
- [x] `ContactForm` memvalidasi panjang maksimal (`name <= 120`, `subject <= 150`, `message` 10â€“3000 karakter) dan menolak payload whitespace-only.
- [x] Rate-limit handler mengembalikan status `429` dengan body RFC 7807 / JSON konsisten untuk AJAX dan pesan ramah untuk HTML.
- [x] Validator upload di `portfolio/validators.py` membatasi ukuran file (`<= 5MB` gambar, `<= 10MB` PDF) dan memblokir upload `.svg` mentah atau memvalidasi magic bytes/ekstensi aman.
- [x] Kegagalan `send_mail` dicatat ke `logger.warning` alih-alih ditelan diam-diam.
**Verification:**
- [x] Unit test untuk batas panjang form, rate limit 429 JSON response, dan upload size/extension rejection lulus.
**Dependencies:** Task 4  
**Files likely touched:** `portfolio/forms.py`, `portfolio/views.py`, `portfolio/models.py`, `portfolio/validators.py`, `portfolio/tests/test_views.py`  
**Estimated scope:** Medium (5 files)

### Checkpoint 2: After Tasks 4-5
- [x] Semua test keamanan & validasi input lulus
- [x] `python manage.py check --deploy` terverifikasi

---

## Task 6: Add `Publication` Model, DB Indexes & Canonical Slug Routing
**Description:** Menambahkan model `Publication` (judul, penulis, jurnal/penerbit, tahun/tanggal terbit, volume/edisi, DOI, URL paper, abstrak ringkas, badge indeks seperti SINTA/Scopus, `is_featured`, `ordering`) beserta registrasi di Django Admin, menambahkan `db_index=True` pada field filter/sort utama (`featured`, `created_at`, `is_featured`, `ordering`), serta memigrasikan routing detail proyek ke `/projects/<slug:slug>/` dengan redirect `301` dari `/projects/<int:pk>/`.
**Acceptance criteria:**
- [x] Model `Publication` dan migration baru dibuat tanpa merusak data yang ada.
- [x] `Project.get_absolute_url()` mengarah ke `/projects/<slug>/`; `ProjectSitemap` menggunakan slug.
- [x] Akses `/projects/<pk>/` melakukan HTTP `301` redirect ke `/projects/<slug>/`.
- [x] `PublicationAdmin` terdaftar rapi di `portfolio/admin.py`.
**Verification:**
- [x] `python manage.py makemigrations --check --dry-run` tidak mendeteksi pending migration.
- [x] Test model `Publication` dan redirect `301` `/projects/<pk>/` lulus.
**Dependencies:** Task 5  
**Files likely touched:** `portfolio/models.py`, `portfolio/admin.py`, `portfolio/urls.py`, `portfolio/views.py`, `portfolio/sitemaps.py`  
**Estimated scope:** Medium (5 files)

---

## Task 7: Clean Service/Selector Layer & Versioned REST API (RFC 7807)
**Description:** Memisahkan query pengambilan data ke `portfolio/selectors.py` dan logika contact/notification ke `portfolio/services/contact_service.py`, serta menyediakan endpoint JSON REST API (`/api/v1/health/`, `/api/v1/profile/`, `/api/v1/projects/`, `/api/v1/publications/`) dengan schema serialisasi eksplisit dan penanganan error standar **RFC 7807 (`application/problem+json`)**.
**Acceptance criteria:**
- [x] `GET /api/v1/health/` mengembalikan status `200` (`{"status": "ok", "database": "connected"}`) atau `503` Problem Details jika DB gagal.
- [x] `GET /api/v1/projects/` mendukung filter `?featured=true`, `?category=...`, `?q=...`, dan pagination (`limit`/`offset`).
- [x] `GET /api/v1/publications/` dan `GET /api/v1/profile/` mengembalikan JSON terstruktur tanpa mengekspos PII privat (`ContactMessage` tidak pernah terekspos).
- [x] Semua error API (400, 404, 429, 500) menggunakan format RFC 7807 (`type`, `title`, `status`, `detail`, `instance`).
**Verification:**
- [x] Test API lengkap (`portfolio/tests/test_api.py`) lulus 100%.
**Dependencies:** Task 6  
**Files likely touched:** `portfolio/selectors.py`, `portfolio/services/contact_service.py`, `portfolio/api.py`, `portfolio/urls.py`, `portfolio/tests/test_api.py`  
**Estimated scope:** Medium (5 files)

### Checkpoint 3: After Tasks 6-7
- [x] Migrasi database bersih dan dapat direproduksi
- [x] Seluruh unit test, view test, dan API test lulus

---

## Task 8: Synchronize 7 New Flagship GitHub Projects & Verified Publications
**Description:** Memperbarui `scripts/sync_github_projects.py` (dan/atau management command idempoten `sync_portfolio`) agar memuat 7 proyek terbaru dari GitHub (`aeroguard-galodo`, `AETHER-DC-GreenOps-AI`, `telco-retention-decision-engine`, `apexfin-ai`, `pothole-classification-photometric-robustness`, `Optimasi-Deteksi-Objek-Kecil-pada-Citra-UAV-Menggunakan-YOLOv8-dengan-P2-CBAM-dan-Wise-IoU-Loss`, `Intelligent-Transportation-System-Sitinjau-Lawuik`) beserta metrik terverifikasi dan live demo URLs, serta memasukkan publikasi *Jurnal KomtekInfo* (`10.35134/komtekinfo.v10i4.720`) ke tabel `Publication`.
**Acceptance criteria:**
- [x] Tidak ada angka atau metrik proyek/publikasi yang dikarang; semuanya sesuai README resmi dan metadata Crossref.
- [x] Tautan demo aktif (`aether-dc-greenops-ai.streamlit.app`, `telco-retention-decision-engine-maheza.streamlit.app`) terpasang di field `demo_link`.
- [x] Proyek dikelompokkan dengan tag/skill yang tepat termasuk skill baru yang relevan (mis. DuckDB, FastAPI, PyTorch, Qdrant, YOLOv8, ONNX, MapLibre).
**Verification:**
- [x] Jalankan command sync pada DB uji / lokal dan verifikasi jumlah serta integritas field tanpa duplikasi slug.
**Dependencies:** Task 7  
**Files likely touched:** `scripts/sync_github_projects.py`, `portfolio/management/commands/seed_profile.py`  
**Estimated scope:** Small (2 files)

---

## Task 9: Synchronize Profile, Experiences, Certificates & LinkedIn Additions
**Description:** Menyatukan `seed_profile.py` dan `scripts/populate_clean_data.py` menjadi satu sumber kebenaran (*Single Source of Truth*) yang sinkron dengan profil terkini (`Research Assistant & AI / Data Engineer`), pengalaman, pendidikan, sertifikasi, dan item tambahan dari LinkedIn yang dikonfirmasi oleh user.
**Acceptance criteria:**
- [x] `seed_profile.py` tidak lagi berisi data usang 6 proyek atau deskripsi lama.
- [x] Seluruh metrik hero (`project_count`, `experience_count`, `certificate_count`, `skill_count`, `publication_count`) dinamis dari DB tanpa angka hardcoded di template.
**Verification:**
- [x] `python manage.py seed_profile` idempoten (dijalankan 2x tidak membuat data ganda) dan semua test lulus.
**Dependencies:** Task 8  
**Files likely touched:** `portfolio/management/commands/seed_profile.py`, `scripts/populate_clean_data.py`  
**Estimated scope:** Small (2 files)

### Checkpoint 4: After Tasks 8-9
- [x] Seluruh konten proyek, publikasi, skill, pengalaman, dan profil terverifikasi konsisten

---

## Task 10: Craftsman UI Design Tokens (OKLCH) & WCAG 2.1 AA Accessibility Fixes
**Description:** Memperbarui `static/css/custom.css` ke token warna OKLCH terkalibrasi, menaikkan kontras teks sekunder agar lolos WCAG 2.1 AA (`>= 4.5:1`), memperbesar seluruh tombol/ikon interaktif ke minimal `44x44px` (`min-w-[44px] min-h-[44px]`), memperbaiki semantic `role="tab"` + `aria-selected` pada filter proyek, serta menghapus animasi pulse berlebihan pada 15+ kartu proyek.
**Acceptance criteria:**
- [x] Kontras teks metadata tidak lagi menggunakan `text-slate-500` di atas permukaan gelap (minimal `text-slate-400`/`oklch(0.72 0.015 250)`).
- [x] Tombol filter proyek menggunakan `role="tab"` dan JS memperbarui `aria-selected="true/false"`.
- [x] Ikon sosial footer dan tombol aksi kartu memiliki target sentuh `>= 44x44px`.
**Verification:**
- [x] Uji keyboard navigation (`Tab`, `Enter`, `Escape`) dan verifikasi markup a11y pada template.
**Dependencies:** Task 3  
**Files likely touched:** `static/css/custom.css`, `templates/base.html`, `templates/home.html`, `static/js/portfolio.js`  
**Estimated scope:** Medium (4 files)

---

## Task 11: Publications Section, Domain Project Filtering & 6 UI States Polish
**Description:** Menambahkan section **Publikasi & Riset Ilmiah (`#publications`)** beserta JSON-LD `ScholarlyArticle`, mengganti filter proyek dari kategori Skill (`Languages`/`Frameworks`) menjadi kategori Domain Rekayasa (`All`, `Computer Vision & Edge AI`, `Data Engineering & MLOps`, `Generative AI & RAG`, `ML & Predictive Analytics`, `Full-Stack & Mobile`) + kolom pencarian instan, menangani **Empty State** saat filter/search kosong, memperlihatkan ringkasan awal 6 proyek unggulan dengan tombol ekspansi ke semua proyek (mengurangi beban DOM awal), serta merapikan `templates/project_detail.html` dan menghapus script duplikat di `about.html`/`projects.html`.
**Acceptance criteria:**
- [x] Section `#publications` menampilkan artikel jurnal & DOI clickable.
- [x] Filter domain + pencarian proyek memiliki Empty State dengan tombol "Reset Filter" dan fallback visual SVG saat gambar proyek gagal dimuat (`onerror`).
- [x] Angka `"8 Pengalaman..."` yang hardcoded di `home.html` diganti menjadi dinamis `{{ experience_count }}`.
- [x] `templates/about.html` dan `templates/projects.html` tidak lagi menduplikasi logika scroll di `base.html`.
**Verification:**
- [x] Test view untuk halaman utama, detail proyek (by slug), dan kelengkapan section publikasi lulus.
**Dependencies:** Task 6, Task 10  
**Files likely touched:** `templates/home.html`, `templates/project_detail.html`, `templates/about.html`, `templates/projects.html`, `templates/base.html`  
**Estimated scope:** Medium (5 files)

### Checkpoint 5: After Tasks 10-11
- [x] Seluruh fitur UI, aksesibilitas, filter domain, dan halaman detail terverifikasi bersih

---

## Task 12: DevOps, Repo Hygiene, SEO Alignment & CI Hardening
**Description:** Memperbaiki typo `/reUser-agent: *` di `templates/robots.txt`, menghapus `static/robots.txt` duplikat, menyinkronkan canonical URL dengan `SITE_URL` env var (menghindari broken domain `mahezanovrayuda.com` jika DNS belum aktif), menambahkan `staticfiles_build/` ke `.gitignore` dan meng-untrack dari git (`git rm -r --cached staticfiles_build`), memindahkan/membersihkan script yatim di root (`update_home_cert.py`, `migrate_cloudinary.py`, `skills/` duplikat), memperbarui `README.md` agar 100% jujur dengan stack aktual, dan memperkuat `.github/workflows/ci.yml` (menambah `manage.py check --deploy` + build CSS check).
**Acceptance criteria:**
- [x] `GET /robots.txt` valid (`User-agent: *`, `Allow: /`, `Sitemap: ...`).
- [x] `staticfiles_build/` tidak lagi di-track di Git index dan tercantum di `.gitignore`.
- [x] `README.md` akurat menggambarkan arsitektur Django 5 + Vercel Edge Cache + REST API + Tailwind v4.
- [x] CI workflow menjalankan test suite, `ruff check .`, dan `manage.py check`.
**Verification:**
- [x] `git status` bersih dari file generated, `python manage.py test` lulus 100%, `ruff check .` (jika terpasang) bersih.
**Dependencies:** Task 1â€“11  
**Files likely touched:** `templates/robots.txt`, `.gitignore`, `.github/workflows/ci.yml`, `README.md`, `config/settings.py`  
**Estimated scope:** Medium (5 files + git cleanup)

### Checkpoint 6: Final Production Readiness Gate
- [x] Seluruh unit test, API test, security test, dan view test lulus 100%
- [x] Benchmark ulang `GET /` (verifikasi cache headers, jumlah query SQL, ukuran HTML, dan waktu respons)
- [x] Update knowledge graph (`graphify update .`) sesuai aturan repository
