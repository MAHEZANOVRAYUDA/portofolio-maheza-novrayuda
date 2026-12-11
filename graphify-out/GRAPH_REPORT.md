# Graph Report - portofolio-maheza-novrayuda  (2026-12-11)

## Corpus Check
- 68 files · ~35,074 words
- Verdict: corpus is large enough that graph structure adds value.

## Summary
- 481 nodes · 701 edges · 49 communities (25 shown, 13 thin omitted)
- Extraction: 90% EXTRACTED · 10% INFERRED · 0% AMBIGUOUS · INFERRED: 70 edges (avg confidence: 0.94)
- Token cost: 0 input · 0 output

## Graph Freshness
- Built from commit: `4768fb94`
- Run `git rev-parse HEAD` and compare to check if the graph is stale.
- Run `graphify update .` after code changes (no API cost).

## Community Hubs (Navigation)
- api.py
- Task List & Phasing
- todo.md
- validators.py
- 4. Checklist perbaikan konkret per halaman
- SEO Strategy — Agar "Maheza Novrayuda" Muncul Teratas di Google
- 2. Perbaikan yang direkomendasikan
- Roadmap Eksekusi — Checklist Bertahap untuk Antigravity
- portfolio.js
- Security — Hardening untuk Production
- System Design — Alur Data, Caching, Skalabilitas
- Deployment — Vercel (Django) Langkah demi Langkah
- CraftsmanUIAndAccessibilityTest
- Content Strategy — Isi Ulang Konten Portofolio
- Architecture — Keputusan Arsitektur
- DevOps — CI/CD, Testing, Monitoring
- Arsitektur & Fitur Utama
- Ringkasan Analisis — Portofolio Maheza Novrayuda
- SecurityHeadersMiddleware
- 0007_alter_education_degree_experience.py
- package.json
- views.py
- RestApiContractTest
- ollama
- ProjectSitemap
- Project
- Profile
- admin.py
- vercel.json
- PortfolioConfig
- main
- build_files.sh
- 0001_initial.py
- 0002_contactmessage_profile_about_long_profile_avatar_and_more.py
- 0003_achievement_certificate.py
- 0004_education_rename_twitter_url_profile_instagram_url_and_more.py
- 0005_certificate_file_alter_certificate_image.py
- 0006_alter_certificate_file_alter_project_document_and_more.py

## God Nodes (most connected - your core abstractions)
1. `Project` - 37 edges
2. `Profile` - 34 edges
3. `Experience` - 19 edges
4. `ContactForm` - 18 edges
5. `get_portfolio_overview()` - 18 edges
6. `Skill` - 17 edges
7. `Publication` - 15 edges
8. `sync_portfolio_data()` - 15 edges
9. `Achievement` - 14 edges
10. `Task List & Phasing` - 13 edges

## Surprising Connections (you probably didn't know these)
- `setup()` --uses--> `Profile`  [INFERRED]
  scripts/setup_project.py → portfolio/models.py
- `ProfileAdmin` --uses--> `Profile`  [INFERRED]
  portfolio/admin.py → portfolio/models.py
- `_serialize_project()` --uses--> `Project`  [INFERRED]
  portfolio/api.py → portfolio/models.py
- `projects_list_api()` --uses--> `Project`  [INFERRED]
  portfolio/api.py → portfolio/models.py
- `project_detail_api()` --uses--> `Project`  [INFERRED]
  portfolio/api.py → portfolio/models.py

## Import Cycles
- None detected.

## Communities (49 total, 13 thin omitted)

### Community 0 - "api.py"
Cohesion: 0.11
Nodes (29): ensure_csrf_cookie, JsonResponse, health_api(), profile_api(), project_detail_api(), projects_list_api(), publications_list_api(), cache_control (+21 more)

### Community 1 - "Task List & Phasing"
Cohesion: 0.10
Nodes (19): Architecture Decisions, Checkpoint 1: Performance & Caching Verification, Checkpoint 2: Security Audit Verification, Checkpoint 3: Backend & API Contract Verification, Checkpoint 4: Data Integrity & Zero-Hallucination Verification, Checkpoint 5: UI/UX & Accessibility Verification, Checkpoint 6: Final Production Gate, Implementation Plan: Audit Menyeluruh & Industrial-Grade Upgrade Portofolio Maheza Novrayuda (+11 more)

### Community 2 - "todo.md"
Cohesion: 0.11
Nodes (18): Checkpoint 1: After Tasks 1-3, Checkpoint 2: After Tasks 4-5, Checkpoint 3: After Tasks 6-7, Checkpoint 4: After Tasks 8-9, Checkpoint 5: After Tasks 10-11, Checkpoint 6: Final Production Readiness Gate, Task 10: Craftsman UI Design Tokens (OKLCH) & WCAG 2.1 AA Accessibility Fixes, Task 11: Publications Section, Domain Project Filtering & 6 UI States Polish (+10 more)

### Community 3 - "validators.py"
Cohesion: 0.18
Nodes (13): Migration, Migration, Migration, Validate extension and byte size on newly uploaded files while allowing…, validate_document_file_size(), _validate_file_size(), validate_icon_file_size(), validate_image_file_size() (+5 more)

### Community 4 - "4. Checklist perbaikan konkret per halaman"
Cohesion: 0.17
Nodes (11): 1. Masalah utama saat ini, 2. Rencana migrasi (untuk Antigravity eksekusi), 3. Perbaikan UX/UI berdasarkan referensi portofolio developer terbaik 2026, 4. Checklist perbaikan konkret per halaman, 5. Aksesibilitas (WCAG) — sering dilewatkan tapi berpengaruh ke citra profesional, `about.html` & `contact.html`, `base.html`, Frontend — Revisi Tampilan & UX (+3 more)

### Community 5 - "SEO Strategy — Agar "Maheza Novrayuda" Muncul Teratas di Google"
Cohesion: 0.17
Nodes (11): 1. Technical SEO — fondasi wajib, 2. Performance SEO (Core Web Vitals), 3. Off-page SEO — backlink & sinyal eksternal (paling berdampak untuk ranking nama), 4. Content marketing jangka menengah (opsional tapi berdampak besar), 5. Checklist ringkas eksekusi Antigravity, a. Title & meta description yang selalu memuat nama lengkap, b. JSON-LD structured data `Person` — sinyal kuat untuk Google Knowledge Panel, c. `sitemap.xml` dan `robots.txt` (+3 more)

### Community 6 - "2. Perbaikan yang direkomendasikan"
Cohesion: 0.18
Nodes (10): 1. Penilaian model eksisting, 2. Perbaikan yang direkomendasikan, 3. Testing dasar yang harus ditambahkan, 4. API (opsional, untuk pengembangan masa depan), a. `ContactForm` & anti-spam, b. Notifikasi contact message, Backend — Perbaikan Model, Form, dan Admin, c. Optimasi query (+2 more)

### Community 7 - "Roadmap Eksekusi — Checklist Bertahap untuk Antigravity"
Cohesion: 0.20
Nodes (9): Fase 1 — Konten & Data (tanpa risiko merusak apa pun), Fase 2 — Backend hardening, Fase 3 — Frontend migration, Fase 4 — Security, Fase 5 — SEO, Fase 6 — DevOps & CI, Fase 7 — Deployment ke Vercel, Fase 8 — Pasca-launch (aksi manual Maheza, di luar kemampuan Antigravity) (+1 more)

### Community 9 - "Security — Hardening untuk Production"
Cohesion: 0.22
Nodes (8): 1. Temuan dari `config/settings.py` saat ini, 2. Security headers yang wajib ditambahkan, 3. Proteksi form Contact dari spam/abuse, 4. Proteksi Django Admin, 5. Perlindungan data pribadi pengunjung (privasi dasar), 6. Dependency & supply chain, 7. Upload file — validasi tipe & ukuran, Security — Hardening untuk Production

### Community 10 - "System Design — Alur Data, Caching, Skalabilitas"
Cohesion: 0.25
Nodes (7): 1. Alur data utama, 2. Caching (opsional, terapkan jika traffic mulai terasa lambat), 3. Skalabilitas — kapan perlu dipikirkan lebih lanjut?, 4. Rencana pertumbuhan bertahap (jika portofolio berkembang jadi blog/CMS pribadi), Alur submit form Contact, Request halaman Home, System Design — Alur Data, Caching, Skalabilitas

### Community 11 - "Deployment — Vercel (Django) Langkah demi Langkah"
Cohesion: 0.25
Nodes (7): 1. Perbaiki `vercel.json` — format lama sudah usang, 2. Environment Variables yang wajib diset di Vercel Dashboard, 3. Setup database PostgreSQL gratis (pilih salah satu), 4. Custom domain — penting untuk kepercayaan & SEO, 5. Checklist sebelum go-live, 6. Alternatif jika Vercel terasa terlalu terbatas untuk Django, Deployment — Vercel (Django) Langkah demi Langkah

### Community 13 - "Content Strategy — Isi Ulang Konten Portofolio"
Cohesion: 0.29
Nodes (6): 1. Instruksi untuk Antigravity, 2. Draf `Profile` (edit sebelum publish), 3. Draf Skill (kategori sudah sesuai `Skill.Category` di model), 4. Draf `Project` (isi dari repo GitHub publik kamu — sinkronkan deskripsi & link), 5. Prinsip copywriting untuk seluruh isi situs, Content Strategy — Isi Ulang Konten Portofolio

### Community 14 - "Architecture — Keputusan Arsitektur"
Cohesion: 0.29
Nodes (6): 1. Gaya arsitektur, 2. Kenapa komponen ini dipilih, 3. Batasan arsitektur yang perlu disadari, 4. Struktur folder yang direkomendasikan (evolusi dari yang sudah ada), 5. Prinsip desain yang dipegang di seluruh paket dokumen ini, Architecture — Keputusan Arsitektur

### Community 15 - "DevOps — CI/CD, Testing, Monitoring"
Cohesion: 0.29
Nodes (6): 1. `build_files.sh` — perbarui untuk mencakup build frontend, 2. GitHub Actions — CI untuk setiap push/PR, 3. Migrasi database — solusi untuk keterbatasan serverless, 4. Monitoring & error tracking, 5. Branching strategy sederhana, DevOps — CI/CD, Testing, Monitoring

### Community 16 - "Arsitektur & Fitur Utama"
Cohesion: 0.29
Nodes (6): 1. Vercel Edge Caching & Fast First Paint, 2. Security & OWASP Hardening, 3. Clean Backend, Publications & Versioned REST API (RFC 7807), Arsitektur & Fitur Utama, Maheza Novrayuda — AI, Data Engineering & Computer Vision Portfolio, Menjalankan di Lokal

### Community 17 - "Ringkasan Analisis — Portofolio Maheza Novrayuda"
Cohesion: 0.33
Nodes (5): 1. Apa yang sudah ada (kondisi saat ini), 2. Data nyata tentang kamu (hasil riset publik), 3. Urutan eksekusi yang direkomendasikan untuk Antigravity, 4. Batasan penting yang harus diketahui dari awal, Ringkasan Analisis — Portofolio Maheza Novrayuda

### Community 30 - "package.json"
Cohesion: 0.11
Nodes (17): author, description, devDependencies, autoprefixer, postcss, tailwindcss, @tailwindcss/cli, keywords (+9 more)

### Community 37 - "views.py"
Cohesion: 0.07
Nodes (19): DetailView, FormView, method_decorator, ContactForm, Meta, get_project_neighbors(), Return previous and next projects relative to created_at ordering., Persist a validated contact message and attempt email notification safely. (+11 more)

### Community 38 - "RestApiContractTest"
Cohesion: 0.07
Nodes (8): ContactMessage, PublicationAndSlugRoutingTest, TestCase, RestApiContractTest, ContactFormTest, ExperienceViewIntegrationTest, PortfolioViewsTest, TestCase

### Community 45 - "ollama"
Cohesion: 0.14
Nodes (13): name, name, model, llama3.2:1b, llama3:latest, models, name, npm (+5 more)

### Community 50 - "ProjectSitemap"
Cohesion: 0.31
Nodes (3): ProjectSitemap, StaticViewSitemap, Sitemap

### Community 53 - "Project"
Cohesion: 0.07
Nodes (35): BaseCommand, Command, Achievement, Category, Certificate, DomainCategory, Education, EmploymentType (+27 more)

### Community 58 - "Profile"
Cohesion: 0.10
Nodes (7): _generate_unique_slug(), Profile, Generate a unique slug for a model instance without colliding on existing rows., ProfileSingletonTest, EdgeCachingAndCsrfDecouplingTest, TestCase, setup()

### Community 62 - "admin.py"
Cohesion: 0.13
Nodes (11): action, AchievementAdmin, CertificateAdmin, ContactMessageAdmin, EducationAdmin, ExperienceAdmin, ProfileAdmin, ProjectAdmin (+3 more)

### Community 72 - "vercel.json"
Cohesion: 0.40
Nodes (4): buildCommand, builds, outputDirectory, rewrites

## Knowledge Gaps
- **147 isolated node(s):** `build_files.sh script`, `$schema`, `model`, `npm`, `name` (+142 more)
  These have ≤1 connection - possible missing edges or undocumented components. (Counts symbols only; 304 node(s) total have ≤1 connection when file, concept and rationale nodes are included.)
- **13 thin communities (<3 nodes) omitted from report** — run `graphify query` to explore isolated nodes.

## Suggested Questions
_Questions this graph is uniquely positioned to answer:_

- **Why does `Project` connect `Project` to `api.py`, `views.py`, `RestApiContractTest`, `ProjectSitemap`, `Profile`, `admin.py`?**
  _High betweenness centrality (0.069) - this node is a cross-community bridge._
- **Why does `Profile` connect `Profile` to `RestApiContractTest`, `views.py`, `Project`, `admin.py`?**
  _High betweenness centrality (0.063) - this node is a cross-community bridge._
- **Why does `get_portfolio_overview()` connect `Project` to `api.py`, `Profile`, `views.py`?**
  _High betweenness centrality (0.019) - this node is a cross-community bridge._
- **Are the 17 inferred relationships involving `Project` (e.g. with `project_detail_api()` and `projects_list_api()`) actually correct?**
  _`Project` has 17 INFERRED edges - model-reasoned connections that need verification._
- **Are the 13 inferred relationships involving `Profile` (e.g. with `ProfileAdmin` and `get_portfolio_overview()`) actually correct?**
  _`Profile` has 13 INFERRED edges - model-reasoned connections that need verification._
- **Are the 5 inferred relationships involving `Experience` (e.g. with `get_portfolio_overview()` and `sync_portfolio_data()`) actually correct?**
  _`Experience` has 5 INFERRED edges - model-reasoned connections that need verification._
- **Are the 6 inferred relationships involving `ContactForm` (e.g. with `ContactMessage` and `ContactValidationAndRateLimitTest`) actually correct?**
  _`ContactForm` has 6 INFERRED edges - model-reasoned connections that need verification._