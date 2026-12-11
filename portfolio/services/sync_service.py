from datetime import date

from portfolio.models import (
    Achievement,
    Education,
    Experience,
    Profile,
    Project,
    Publication,
    Skill,
)


def _ensure_and_deduplicate_skills(skill_specs: list[tuple[str, str]]) -> dict[str, Skill]:
    """Ensure canonical skills exist, merge case-duplicate skills, and preserve uploaded icons."""
    # Canonical casing map for messy legacy entries
    canonical_renames = {
        'mysql': 'MySQL',
        'numpy': 'NumPy',
        'pandas': 'Pandas',
        'tensorflow': 'TensorFlow',
        'pytorch': 'PyTorch',
        'hugging face': 'Hugging Face',
        'jupyter notebook': 'Jupyter Notebook',
        'ml flow': 'MLflow',
        'mlflow': 'MLflow',
        'javascript': 'JavaScript',
        'php': 'PHP',
        'cursor': 'Cursor',
    }

    # First pass: merge duplicates sharing the same lowercased name or canonical alias
    all_skills = list(Skill.objects.all().order_by('id'))
    grouped: dict[str, list[Skill]] = {}
    for skill in all_skills:
        canonical_name = canonical_renames.get(skill.name.strip().lower(), skill.name.strip())
        grouped.setdefault(canonical_name.lower(), []).append(skill)

    spec_categories = {name.lower(): cat for name, cat in skill_specs}

    for key, group in grouped.items():
        canonical_name = canonical_renames.get(key, group[0].name.strip())
        # Prefer the skill that already has an icon uploaded
        primary = next((s for s in group if bool(s.icon)), group[0])
        target_category = spec_categories.get(key, primary.category)

        changed = False
        if primary.name != canonical_name:
            primary.name = canonical_name
            changed = True
        if primary.category != target_category:
            primary.category = target_category
            changed = True
        if changed:
            primary.save()

        for dup in group:
            if dup.pk == primary.pk:
                continue
            for proj in dup.projects.all():
                proj.skills.add(primary)
            for exp in dup.experiences.all():
                exp.skills.add(primary)
            dup.delete()

    existing_by_lower: dict[str, Skill] = {s.name.lower(): s for s in Skill.objects.all()}
    for name, category in skill_specs:
        key = name.lower()
        if key not in existing_by_lower:
            existing_by_lower[key] = Skill.objects.create(name=name, category=category)
    return existing_by_lower


def _resolve_skills(names: list[str], skill_map: dict[str, Skill]) -> list[Skill]:
    resolved: list[Skill] = []
    seen_ids: set[int] = set()
    for raw_name in names:
        key = raw_name.lower()
        match = skill_map.get(key)
        if not match:
            for existing_key, skill in skill_map.items():
                if key in existing_key or existing_key in key:
                    match = skill
                    break
        if match and match.pk not in seen_ids:
            resolved.append(match)
            seen_ids.add(match.pk)
    return resolved


def sync_portfolio_data() -> dict[str, int]:
    """Idempotently synchronize Profile, Education, Skills, Experiences, Publications, Achievements, and 21 Projects."""
    # 1. Profile (preserve existing avatar, resume_link, phone, instagram_url)
    profile = Profile.objects.first() or Profile()
    profile.name = 'Maheza Novrayuda'
    profile.hero_title = 'AI & Data Engineer · Research Assistant'
    profile.location = 'Padang, Sumatera Barat, Indonesia'
    profile.github_url = 'https://github.com/MAHEZANOVRAYUDA'
    profile.linkedin_url = 'https://www.linkedin.com/in/mahezanovrayuda'
    if not profile.email:
        profile.email = 'mahezanovrayuda@gmail.com'
    profile.bio = (
        'AI & Data Engineer sekaligus Research Assistant di LPPM UPI YPTK Padang yang membangun sistem cerdas '
        'end-to-end—mulai dari arsitektur Medallion Lakehouse, pemodelan prediktif skala ratusan ribu data, '
        'dan Hybrid RAG anti-halusinasi, hingga Edge AI & Computer Vision untuk pemantauan lalu lintas serta '
        'mitigasi bencana. Berpengalaman dalam pengamanan infrastruktur data center pemerintah, proyek industri '
        'bermetrik tinggi, dan publikasi riset ilmiah peer-reviewed.'
    )
    profile.about_long = (
        'Saya membangun sistem kecerdasan buatan dan rekayasa data yang dirancang untuk bekerja andal di dunia nyata—'
        'bukan sekadar eksperimen di notebook. Sebagai Research Assistant di LPPM Universitas Putra Indonesia YPTK '
        'Padang, saya memimpin pengembangan sistem terapan di bidang Computer Vision, Edge AI (integrasi drone dan '
        'perangkat keras Raspberry Pi 5 + Hailo NPU), serta Explainable AI untuk keandalan model visual.\n\n'
        'Di luar riset kampus, saya memiliki rekam jejak langsung di lingkungan operasional dan industri: melakukan '
        'audit forensik terhadap 450.000+ log SSH dan 213.000+ traffic Nginx di Data Center Diskominfo Padang, '
        'membangun Credit Risk Scoring Engine pada 466.285 data pinjaman bersama ID/X Partners x Rakamin Academy '
        'dengan akurasi 97,86% dan AUC 97,35%, serta berkontribusi dalam program akselerasi talenta AI nasional '
        'Digistar Club dan Indigo Telkom.\n\n'
        'Setiap sistem yang saya rancang berpegang pada tiga standar utama: data pipeline yang bersih dan teruji, '
        'evaluasi berbasis metrik empiris yang dapat diaudit, serta arsitektur modular yang siap di-deploy ke produksi.'
    )
    profile.save()

    # 2. Education (strictly university level, remove stale SMA/AI-slop)
    Education.objects.filter(institution__icontains='SMA').delete()
    Education.objects.filter(degree__icontains='SMA').delete()
    Education.objects.update_or_create(
        institution='Universitas Putra Indonesia YPTK Padang',
        defaults={
            'degree': 'S1 Teknik Informatika',
            'start_date': date(2023, 9, 26),
            'end_date': date(2027, 8, 31),
            'description': (
                'Fokus studi pada Rekayasa Perangkat Lunak, Kecerdasan Buatan (AI/ML), '
                'Computer Vision, dan Arsitektur Rekayasa Data.'
            ),
            'ordering': 1,
        },
    )

    # 3. Skills (deduplicated & canonicalized)
    skill_specs = [
        ('Python', Skill.Category.LANGUAGES),
        ('SQL', Skill.Category.LANGUAGES),
        ('JavaScript', Skill.Category.LANGUAGES),
        ('PHP', Skill.Category.LANGUAGES),
        ('Django', Skill.Category.FRAMEWORKS),
        ('FastAPI', Skill.Category.FRAMEWORKS),
        ('Flask', Skill.Category.FRAMEWORKS),
        ('Streamlit', Skill.Category.FRAMEWORKS),
        ('React', Skill.Category.FRAMEWORKS),
        ('Flutter', Skill.Category.FRAMEWORKS),
        ('Pandas', Skill.Category.FRAMEWORKS),
        ('NumPy', Skill.Category.FRAMEWORKS),
        ('Scikit-learn', Skill.Category.FRAMEWORKS),
        ('TensorFlow', Skill.Category.FRAMEWORKS),
        ('Keras', Skill.Category.FRAMEWORKS),
        ('PyTorch', Skill.Category.ML_AI),
        ('YOLOv8', Skill.Category.ML_AI),
        ('ONNX', Skill.Category.ML_AI),
        ('LightGBM', Skill.Category.ML_AI),
        ('XGBoost', Skill.Category.ML_AI),
        ('Qdrant', Skill.Category.ML_AI),
        ('RAG Pipelines', Skill.Category.ML_AI),
        ('LLM Integration', Skill.Category.ML_AI),
        ('NLP', Skill.Category.ML_AI),
        ('MLflow', Skill.Category.ML_AI),
        ('Hugging Face', Skill.Category.ML_AI),
        ('Matplotlib', Skill.Category.ML_AI),
        ('Seaborn', Skill.Category.ML_AI),
        ('Jupyter Notebook', Skill.Category.ML_AI),
        ('DuckDB', Skill.Category.CLOUD_DEVOPS),
        ('PostgreSQL', Skill.Category.CLOUD_DEVOPS),
        ('MySQL', Skill.Category.CLOUD_DEVOPS),
        ('Docker', Skill.Category.CLOUD_DEVOPS),
        ('Git & GitHub', Skill.Category.CLOUD_DEVOPS),
        ('Vercel', Skill.Category.CLOUD_DEVOPS),
        ('VS Code', Skill.Category.CLOUD_DEVOPS),
    ]
    skill_map = _ensure_and_deduplicate_skills(skill_specs)

    # 4. Experiences (8 verified entries, clean executive highlights)
    experiences_data = [
        {
            'title': 'Research Assistant',
            'organization': 'LPPM Universitas Putra Indonesia YPTK Padang',
            'employment_type': Experience.EmploymentType.RESEARCH,
            'location': 'Padang, Sumatera Barat, Indonesia',
            'location_type': Experience.LocationType.ON_SITE,
            'start_date': date(2026, 6, 1),
            'end_date': None,
            'is_current': True,
            'description': (
                'Memimpin riset terapan dan rekayasa sistem cerdas lintas disiplin Computer Vision, '
                'Edge AI, dan integrasi perangkat IoT di lingkungan LPPM UPI YPTK Padang.'
            ),
            'highlights': (
                'Merancang dan mengevaluasi arsitektur Computer Vision serta sistem Software Engineering berbasis AI/ML siap implementasi.\n'
                'Mempublikasikan 2 artikel riset peer-reviewed di Jurnal KomtekInfo mengenai optimasi deteksi objek mikro UAV (YOLOv8s-P2-CBAM-WIoU v3) dan uji keandalan peta saliensi Grad-CAM.\n'
                'Mengembangkan prototipe sistem pemetaan cepat mitigasi bencana berbasis Edge AI (Raspberry Pi 5 + Hailo NPU) dan Web-GIS offline-first.'
            ),
            'technologies_summary': 'Software Engineering, Computer Vision, YOLOv8, PyTorch, Edge AI, Python',
            'link': 'https://www.linkedin.com/in/mahezanovrayuda',
            'is_featured': True,
            'ordering': 1,
        },
        {
            'title': 'Data Center Internship',
            'organization': 'Dinas Komunikasi dan Informatika (Diskominfo Padang)',
            'employment_type': Experience.EmploymentType.INTERNSHIP,
            'location': 'Padang, Sumatera Barat, Indonesia',
            'location_type': Experience.LocationType.ON_SITE,
            'start_date': date(2026, 4, 1),
            'end_date': date(2026, 6, 30),
            'is_current': False,
            'description': 'Menjalankan operasi keamanan data center dan penguatan infrastruktur digital layanan publik pemerintah kota.',
            'highlights': (
                'Melakukan analisis forensik pada 450.000+ log autentikasi SSH untuk memetakan serangan brute-force dan botnet dari 872+ threat actor unik.\n'
                'Menganalisis 213.000+ web request Nginx guna mendeteksi vulnerability scanning, SQLi probing, dan credential harvesting.\n'
                'Merumuskan mitigasi terapan (Fail2Ban, SSH key-based auth, IP whitelisting) dan menuntaskan audit keamanan 75 kontrol pada aplikasi web.'
            ),
            'technologies_summary': 'Linux, Nginx, SSH Hardening, Fail2Ban, Log Forensics, Cyber Security',
            'link': 'https://www.linkedin.com/in/mahezanovrayuda',
            'is_featured': True,
            'ordering': 2,
        },
        {
            'title': 'Project-Based Virtual Intern: Data Scientist',
            'organization': 'ID/X Partners x Rakamin Academy',
            'employment_type': Experience.EmploymentType.APPRENTICESHIP,
            'location': 'Indonesia',
            'location_type': Experience.LocationType.REMOTE,
            'start_date': date(2026, 2, 1),
            'end_date': date(2026, 3, 31),
            'is_current': False,
            'description': 'Mengembangkan Credit Scoring Engine berbasis Machine Learning untuk menekan potensi gagal bayar debitur di perusahaan pembiayaan.',
            'highlights': (
                'Membersihkan dan mengolah dataset 466.285 riwayat pinjaman (75 fitur), menangani missing value >40% serta ketidakseimbangan kelas.\n'
                'Membandingkan Logistic Regression, Random Forest, dan Gradient Boosting dengan capaian terbaik Akurasi 97,86% dan AUC 97,35%.\n'
                'Men-deploy aplikasi simulasi penilaian risiko kredit interaktif berbasis Streamlit lengkap dengan kerangka Early Warning System.'
            ),
            'technologies_summary': 'Python, Scikit-Learn, XGBoost, Gradient Boosting, Streamlit, WoE / IV',
            'link': 'https://github.com/MAHEZANOVRAYUDA/credit-risk-analysis',
            'is_featured': True,
            'ordering': 3,
        },
        {
            'title': 'AI Ecosystem & Infrastructure',
            'organization': 'Digistar Club by Telkom Indonesia',
            'employment_type': Experience.EmploymentType.PROGRAM,
            'location': 'Indonesia',
            'location_type': Experience.LocationType.HYBRID,
            'start_date': date(2026, 5, 1),
            'end_date': None,
            'is_current': True,
            'description': 'Bagian dari ekosistem talenta digital nasional Telkom Indonesia pada pilar AI Ecosystem & Infrastructure.',
            'highlights': (
                'Aktif dalam kurikulum DigiConnect, DigiCourse, dan DigiLearn untuk memperdalam arsitektur AI dan infrastruktur cloud-native.\n'
                'Berkolaborasi dengan praktisi industri merancang arsitektur pipeline AI/ML yang skalabel dan siap produksi.'
            ),
            'technologies_summary': 'Cloud-Native, AI/ML Pipeline Architecture, Cloud Computing, Python',
            'link': 'https://www.linkedin.com/in/mahezanovrayuda',
            'is_featured': True,
            'ordering': 4,
        },
        {
            'title': 'National AI Talent Development',
            'organization': 'Indigo Telkom',
            'employment_type': Experience.EmploymentType.PROGRAM,
            'location': 'Jakarta Selatan, DKI Jakarta, Indonesia',
            'location_type': Experience.LocationType.HYBRID,
            'start_date': date(2025, 11, 1),
            'end_date': date(2025, 11, 30),
            'is_current': False,
            'description': 'Program akselerasi talenta AI nasional Indigo Telkom dengan fokus pada Generative AI dan infrastruktur komputasi skala enterprise.',
            'highlights': (
                'Menyelesaikan spesialisasi Alibaba Cloud untuk Generative AI, Model Studio Fundamentals, dan Alibaba Cloud Native for AI (PAI).\n'
                'Mendalami GPU-accelerated computing serta prinsip tata kelola AI yang aman dan bertanggung jawab.'
            ),
            'technologies_summary': 'Generative AI, Alibaba Cloud PAI, Model Studio, GPU Computing, AI Ethics',
            'link': 'https://www.linkedin.com/in/mahezanovrayuda',
            'is_featured': True,
            'ordering': 5,
        },
        {
            'title': 'Dewan Pengawas Organisasi & Divisi Pemrograman',
            'organization': 'UKM IT Cybernetix',
            'employment_type': Experience.EmploymentType.ORGANIZATION,
            'location': 'Padang, Sumatera Barat, Indonesia',
            'location_type': Experience.LocationType.ON_SITE,
            'start_date': date(2024, 4, 1),
            'end_date': None,
            'is_current': True,
            'description': 'Dewan Pengawas Organisasi (Jul 2026 – Sekarang) dan sebelumnya anggota Divisi Pemrograman Backend (Apr 2024 – Jun 2026).',
            'highlights': (
                'Menjalankan fungsi supervisi tata kelola organisasi serta kepatuhan program kerja di UKM IT Cybernetix.\n'
                'Berkontribusi dalam pengembangan sistem backend, pembinaan rekayasa perangkat lunak anggota baru, dan eksekusi teknis program IT kampus.'
            ),
            'technologies_summary': 'Backend Engineering, Python, Leadership, System Design',
            'link': 'https://www.linkedin.com/in/mahezanovrayuda',
            'is_featured': True,
            'ordering': 6,
        },
        {
            'title': 'Data Engineer Bootcamp',
            'organization': 'Dsarea (digitalskillsarea)',
            'employment_type': Experience.EmploymentType.BOOTCAMP,
            'location': 'Indonesia',
            'location_type': Experience.LocationType.REMOTE,
            'start_date': date(2026, 6, 1),
            'end_date': date(2026, 7, 31),
            'is_current': False,
            'description': 'Pelatihan intensif Data Engineering yang berfokus pada perancangan pipeline streaming & batch skala industri.',
            'highlights': (
                'Membangun alur orkestrasi data, ingestion real-time dengan Apache Kafka, dan containerization layanan berbasis Docker.\n'
                'Menuntaskan proyek akhir arsitektur pipeline data dan pemodelan data warehouse.'
            ),
            'technologies_summary': 'Docker, Apache Kafka, ETL Pipelines, SQL, Data Warehouse',
            'link': 'https://www.linkedin.com/in/mahezanovrayuda',
            'is_featured': True,
            'ordering': 7,
        },
        {
            'title': 'Data Science & Machine Learning Student',
            'organization': 'Dicoding Academy',
            'employment_type': Experience.EmploymentType.INTERNSHIP,
            'location': 'Bandung, Jawa Barat, Indonesia',
            'location_type': Experience.LocationType.REMOTE,
            'start_date': date(2024, 9, 1),
            'end_date': date(2024, 12, 31),
            'is_current': False,
            'description': 'Program pelatihan intensif Data Science dan Machine Learning bersertifikasi kompetensi industri.',
            'highlights': (
                'Menguasai siklus penuh data science: akuisisi data, analisis eksploratif (EDA), feature engineering, pemodelan prediktif, dan validasi metrik.\n'
                'Membangun beragam proyek analitik dan model klasifikasi menggunakan Python, Pandas, dan Scikit-Learn.'
            ),
            'technologies_summary': 'Python, Data Science, Machine Learning, Pandas, Scikit-Learn',
            'link': 'https://www.linkedin.com/in/mahezanovrayuda',
            'is_featured': True,
            'ordering': 8,
        },
    ]
    for item in experiences_data:
        Experience.objects.update_or_create(
            title=item['title'],
            organization=item['organization'],
            defaults=item,
        )

    # 5. Verified Peer-Reviewed Publications (Jurnal KomtekInfo + Crossref DOI, zero SINTA mention)
    publications_data = [
        {
            'title': 'Analisis Trade-Off Presisi Recall Modifikasi YOLOv8s Lapisan P2, CBAM, Wise-IoU v3 Deteksi Objek Mikro UAV',
            'slug': 'analisis-trade-off-presisi-recall-modifikasi-yolov8s-p2-cbam-wiou',
            'authors': 'Agung Ramadhanu, Maheza Novrayuda',
            'journal': 'Jurnal KomtekInfo',
            'volume_issue': 'Vol. 10, No. 4',
            'pages': '170–176',
            'published_date': date(2026, 11, 9),
            'doi': '10.35134/komtekinfo.v10i4.720',
            'url': 'https://doi.org/10.35134/komtekinfo.v10i4.720',
            'abstract': (
                'Mengukur secara empiris trade-off presisi dan recall pada arsitektur YOLOv8s yang dimodifikasi '
                'dengan lapisan deteksi resolusi tinggi P2 (stride 4), modul atensi CBAM, serta fungsi kerugian '
                'Wise-IoU v3 untuk meningkatkan ketajaman deteksi objek mikro pada citra udara UAV.'
            ),
            'index_badge': 'Peer-Reviewed · Jurnal KomtekInfo',
            'is_featured': True,
            'ordering': 1,
        },
        {
            'title': 'Evaluasi Keandalan Peta Saliensi Grad-CAM dan Perilaku Galat Lintas Stratum Luminansi pada Klasifikasi Lubang Jalan',
            'slug': 'evaluasi-keandalan-peta-saliensi-grad-cam-klasifikasi-lubang-jalan',
            'authors': 'Agung Ramadhanu, Maheza Novrayuda',
            'journal': 'Jurnal KomtekInfo',
            'volume_issue': 'Vol. 11, No. 3',
            'pages': '181–186',
            'published_date': date(2026, 11, 2),
            'doi': '10.35134/komtekinfo.v11i3.721',
            'url': 'https://doi.org/10.35134/komtekinfo.v11i3.721',
            'abstract': (
                'Menyelidiki validitas dan keandalan visualisasi peta saliensi Grad-CAM melalui uji pengacakan '
                'parameter model (Spearman randomization check) serta memetakan perilaku galat lintas kondisi '
                'pencahayaan pada klasifikasi kerusakan jalan berbasis CNN ringan.'
            ),
            'index_badge': 'Peer-Reviewed · Jurnal KomtekInfo',
            'is_featured': True,
            'ordering': 2,
        },
    ]
    for pub_item in publications_data:
        Publication.objects.update_or_create(
            doi=pub_item['doi'],
            defaults=pub_item,
        )

    # 6. Achievements (impact-focused, zero SINTA mention)
    Achievement.objects.filter(title__icontains='astronomi').delete()
    Achievement.objects.filter(title__icontains='15+ Repositori').delete()
    Achievement.objects.filter(title='Data Scientist Virtual Internship').delete()
    Achievement.objects.filter(title='Data Center Infrastructure & Forensic Security Audit').delete()
    Achievement.objects.filter(title='2 Publikasi Ilmiah Peer-Reviewed (Jurnal KomtekInfo)').delete()
    Achievement.objects.filter(title='21+ Repositori Proyek AI, Riset & Data di GitHub').delete()

    achievements_data = [
        {
            'title': '2 Publikasi Riset Computer Vision Peer-Reviewed',
            'organization': 'Jurnal KomtekInfo · LPPM UPI YPTK Padang',
            'kind': Achievement.Kind.PROJECT,
            'date': date(2026, 11, 9),
            'highlight': '2 Artikel Terbit · Terindeks Crossref DOI',
            'description': (
                'Menulis dan menerbitkan dua penelitian terapan di Jurnal KomtekInfo terkait optimasi deteksi '
                'objek mikro citra UAV (YOLOv8s-P2-CBAM-WIoU v3) dan evaluasi keandalan Explainable AI Grad-CAM '
                'di bawah variasi pencahayaan.'
            ),
            'link': 'https://doi.org/10.35134/komtekinfo.v10i4.720',
            'is_featured': True,
            'ordering': 1,
        },
        {
            'title': 'Audit Forensik & Penguatan Keamanan Data Center Pemerintah',
            'organization': 'Dinas Komunikasi dan Informatika (Diskominfo Padang)',
            'kind': Achievement.Kind.PROJECT,
            'date': date(2026, 6, 25),
            'highlight': '450k+ Log Forensik & Audit 75 Kontrol',
            'description': (
                'Memetakan serangan botnet dari 872+ threat actor melalui analisis forensik 450.000+ log SSH '
                'dan 213.000+ traffic Nginx, sekaligus menuntaskan audit keamanan 75 kontrol pada sistem web.'
            ),
            'link': 'https://www.linkedin.com/in/mahezanovrayuda',
            'is_featured': True,
            'ordering': 2,
        },
        {
            'title': 'Pemodelan Credit Risk Scoring Skala 466k+ Catatan Pinjaman',
            'organization': 'ID/X Partners x Rakamin Academy',
            'kind': Achievement.Kind.PROJECT,
            'date': date(2026, 3, 31),
            'highlight': 'Akurasi 97,86% · AUC-ROC 97,35%',
            'description': (
                'Merancang pipeline pemodelan risiko kredit end-to-end berbasis WoE/IV dan Gradient Boosting '
                'hingga deployment dashboard simulasi risiko kredit interaktif.'
            ),
            'link': 'https://github.com/MAHEZANOVRAYUDA/credit-risk-analysis',
            'is_featured': True,
            'ordering': 3,
        },
        {
            'title': '21+ Sistem AI, Data Engineering & Computer Vision Open-Source',
            'organization': 'GitHub (@MAHEZANOVRAYUDA)',
            'kind': Achievement.Kind.PROJECT,
            'date': date(2026, 12, 10),
            'highlight': '21+ Repositori Terverifikasi & Uji Otomatis',
            'description': (
                'Membangun portofolio sistem siap produksi mulai dari Edge AI mitigasi bencana, Streaming Medallion '
                'Lakehouse, Hybrid RAG anti-halusinasi, hingga optimasi keputusan preskriptif.'
            ),
            'link': 'https://github.com/MAHEZANOVRAYUDA',
            'is_featured': True,
            'ordering': 4,
        },
    ]
    for ach_item in achievements_data:
        Achievement.objects.update_or_create(
            title=ach_item['title'],
            defaults=ach_item,
        )

    # 7. Canonical 21 GitHub Projects (clean Indonesian executive copywriting)
    projects_data = [
        # --- 6 NEW FLAGSHIPS (Oct - Dec 2026) ---
        {
            'title': 'AeroGuard Galodo: Edge-AI & Web-GIS Mitigasi Bencana Offline-First',
            'slug': 'aeroguard-galodo',
            'domain_category': Project.DomainCategory.CV_EDGE,
            'description': (
                'Sistem pemetaan spasial cepat dan deteksi perubahan dampak banjir bandang (galodo) serta tanah '
                'longsor di Sumatera Barat menggunakan citra drone dan perangkat edge portabel Raspberry Pi 5 + '
                'Hailo NPU tanpa ketergantungan internet. Memadukan koreksi distorsi lensa, georeferencing UTM 47S, '
                'segmentasi ONNX, dan dashboard Web-GIS interaktif React + MapLibre GL JS.'
            ),
            'github_link': 'https://github.com/MAHEZANOVRAYUDA/aeroguard-galodo',
            'demo_link': '',
            'created_at': date(2026, 12, 10),
            'metrics': 'Edge AI Drone · RPi 5 Hailo NPU',
            'featured': True,
            'skill_names': ['Python', 'FastAPI', 'ONNX', 'React', 'Docker'],
        },
        {
            'title': 'AETHER-DC: Green AI Data Center Lakehouse & Self-Healing MLOps',
            'slug': 'aether-dc-greenops-ai',
            'domain_category': Project.DomainCategory.DATA_MLOPS,
            'description': (
                'Platform telemetri pusat data ramah energi dengan arsitektur Streaming Medallion Lakehouse '
                '(DuckDB + Redpanda) dan orkestrasi self-healing MLOps. Memantau anomali thermal dan efisiensi '
                'PUE secara real-time, mendeteksi covariate drift (PSI), melakukan hot-swap model LightGBM '
                'di bawah 7 ms, serta mengekspor metrik Prometheus dan UI Streamlit.'
            ),
            'github_link': 'https://github.com/MAHEZANOVRAYUDA/AETHER-DC-GreenOps-AI',
            'demo_link': 'https://aether-dc-greenops-ai.streamlit.app/',
            'created_at': date(2026, 11, 1),
            'metrics': '4.2ms Inferensi · 26/26 Pytest Lulus',
            'featured': True,
            'skill_names': ['Python', 'DuckDB', 'FastAPI', 'LightGBM', 'Streamlit', 'Docker'],
        },
        {
            'title': 'Evaluasi Ketahanan CNN Ringan pada Klasifikasi Lubang Jalan',
            'slug': 'pothole-classification-photometric-robustness',
            'domain_category': Project.DomainCategory.CV_EDGE,
            'description': (
                'Riset ketahanan model visi komputer ringan (MobileNetV3-Large & EfficientNet-B0) menggunakan '
                'augmentasi iluminasi sintetis untuk mendeteksi lubang jalan pada kondisi pencahayaan ekstrem. '
                'Dijalankan dengan protokol Zero-Data-Leakage pada 110 eksperimen serta validasi peta saliensi '
                'Grad-CAM menggunakan uji pengacakan parameter Spearman.'
            ),
            'github_link': 'https://github.com/MAHEZANOVRAYUDA/pothole-classification-photometric-robustness',
            'demo_link': '',
            'created_at': date(2026, 11, 1),
            'metrics': '129.83 FPS MobileNetV3 · 110 Uji',
            'featured': True,
            'skill_names': ['Python', 'PyTorch', 'Jupyter Notebook'],
        },
        {
            'title': 'YOLOv8s-P2-CBAM-WIoU: Optimasi Deteksi Objek Mikro Citra UAV',
            'slug': 'yolov8s-p2-cbam-wiou-uav-micro-object-detection',
            'domain_category': Project.DomainCategory.CV_EDGE,
            'description': (
                'Studi ablasi arsitektur deteksi objek berukuran mikro pada citra udara drone (VisDrone2019-DET) '
                'dengan menambahkan lapisan deteksi resolusi tinggi P2 (stride 4), atensi CBAM, dan fungsi kerugian '
                'Wise-IoU v3. Dievaluasi ketat melalui Paired Bootstrap Resampling (1.000 iterasi), Foreground '
                'Activation Ratio, dan pengukuran latensi per-frame.'
            ),
            'github_link': 'https://github.com/MAHEZANOVRAYUDA/Optimasi-Deteksi-Objek-Kecil-pada-Citra-UAV-Menggunakan-YOLOv8-dengan-P2-CBAM-dan-Wise-IoU-Loss',
            'demo_link': '',
            'created_at': date(2026, 11, 1),
            'metrics': '30.5 FPS · mAP_small 14.16%',
            'featured': True,
            'skill_names': ['Python', 'PyTorch', 'YOLOv8', 'Jupyter Notebook'],
        },
        {
            'title': 'Telco Retention Decision Engine: Causal Uplift & Optimisasi MILP',
            'slug': 'telco-retention-decision-engine',
            'domain_category': Project.DomainCategory.ML_ANALYTICS,
            'description': (
                'Mesin pengambilan keputusan Next-Best-Action untuk retensi pelanggan telekomunikasi yang memadukan '
                'DuckDB Lakehouse, estimasi dampak kausal Multi-Treatment CATE Uplift, dan optimisasi anggaran '
                'kampanye via SciPy HiGHS MILP Knapsack. Dirancang hemat memori (223,5 MB Peak RSS) dengan API '
                'Pydantic v2 dan konsol Streamlit live.'
            ),
            'github_link': 'https://github.com/MAHEZANOVRAYUDA/telco-retention-decision-engine',
            'demo_link': 'https://telco-retention-decision-engine-maheza.streamlit.app/',
            'created_at': date(2026, 10, 31),
            'metrics': '223.5 MB RSS · 17/17 Tes Lulus',
            'featured': True,
            'skill_names': ['Python', 'DuckDB', 'FastAPI', 'Streamlit', 'Pandas', 'Scikit-learn'],
        },
        {
            'title': 'ApexFin AI: Mesin Hybrid RAG Intelijen Finansial Anti-Halusinasi',
            'slug': 'apexfin-ai',
            'domain_category': Project.DomainCategory.GENAI_RAG,
            'description': (
                'Platform analisis laporan keuangan korporasi (SEC Form 10-K/10-Q) berbasis Two-Stage Hybrid RAG '
                '(Dense Vector Qdrant + Sparse BM25Plus). Menjamin akurasi angka melalui modul verifikasi '
                'numerik otomatis (100% Numerical Faithfulness), streaming SSE di FastAPI, inferensi cepat '
                'Groq LPU dengan fallback Gemini, dan teruji oleh 79 skenario tes otomatis.'
            ),
            'github_link': 'https://github.com/MAHEZANOVRAYUDA/apexfin-ai',
            'demo_link': '',
            'created_at': date(2026, 10, 29),
            'metrics': '100% Hit@5 & Faithfulness · 79 Tes',
            'featured': True,
            'skill_names': ['Python', 'FastAPI', 'Qdrant', 'RAG Pipelines', 'LLM Integration', 'NLP'],
        },
        # --- 15 EXISTING CANONICAL PROJECTS ---
        {
            'title': 'Arsitektur Web Portofolio Edge-Cached & REST API (Django 5)',
            'slug': 'modern-ai-data-engineering-portfolio-web-app',
            'domain_category': Project.DomainCategory.FULLSTACK_MOBILE,
            'description': (
                'Platform portofolio profesional dengan optimasi Vercel Edge Caching (lazy CSRF decoupling), '
                'keamanan header CSP ketat, aksesibilitas WCAG 2.1 AA, dan REST API terstandar RFC 7807. '
                'Dibangun menggunakan Django 5, PostgreSQL Neon, Tailwind CSS v4, dan Cloudinary CDN.'
            ),
            'github_link': 'https://github.com/MAHEZANOVRAYUDA/portofolio-maheza-novrayuda',
            'demo_link': 'https://portofolio-maheza-novrayuda.vercel.app',
            'created_at': date(2026, 9, 6),
            'metrics': 'Edge Cached · 38 Automated Tests',
            'featured': False,
            'skill_names': ['Python', 'Django', 'PostgreSQL', 'Vercel', 'Git & GitHub'],
        },
        {
            'title': 'Computer Vision Sitinjau Lauik: Pemantauan Lalu Lintas Cerdas',
            'slug': 'computer-vision-sitinjau-lauik',
            'domain_category': Project.DomainCategory.CV_EDGE,
            'description': (
                'Sistem pemantauan lalu lintas berbasis Computer Vision untuk mendeteksi, menghitung, dan '
                'menganalisis kepadatan kendaraan secara real-time di jalur ekstrem Sitinjau Lauik menggunakan '
                'YOLOv8, containerization Docker, dan dashboard analitik.'
            ),
            'github_link': 'https://github.com/MAHEZANOVRAYUDA/Computer-Vision-Sitinjau-Lauik',
            'demo_link': '',
            'created_at': date(2026, 8, 30),
            'metrics': '30+ FPS Real-Time YOLOv8',
            'featured': False,
            'skill_names': ['Python', 'YOLOv8', 'TensorFlow', 'Docker', 'Jupyter Notebook'],
        },
        {
            'title': 'Olist E-Commerce: Pipeline ETL & Data Warehouse PostgreSQL',
            'slug': 'olist-e-commerce-data-engineering-project',
            'domain_category': Project.DomainCategory.DATA_MLOPS,
            'description': (
                'Pipeline Data Engineering end-to-end untuk dataset Olist Brazilian E-Commerce yang mengolah '
                '100.000+ transaksi dari 9 tabel relasional mentah menjadi star schema data warehouse di '
                'PostgreSQL lengkap dengan visualisasi performa bisnis.'
            ),
            'github_link': 'https://github.com/MAHEZANOVRAYUDA/Olist-E-Commerce-Data-Engineering-Project',
            'demo_link': '',
            'created_at': date(2026, 8, 4),
            'metrics': '100k+ Baris · Star Schema 9 Tabel',
            'featured': False,
            'skill_names': ['Python', 'SQL', 'PostgreSQL', 'Pandas', 'Docker'],
        },
        {
            'title': 'Asisten RAG Perbankan Enterprise (Bank Central Asia)',
            'slug': 'rag-enterprise-banking-assistant-bca',
            'domain_category': Project.DomainCategory.GENAI_RAG,
            'description': (
                'Sistem tanya-jawab berbasis Retrieval-Augmented Generation (RAG) yang terhubung ke dokumen '
                'produk dan regulasi perbankan menggunakan semantic embedding, TiDB vector database, dan LLM '
                'Ollama untuk menghasilkan jawaban faktual yang merujuk langsung ke sumber dokumen.'
            ),
            'github_link': 'https://github.com/MAHEZANOVRAYUDA/RAG-BCA',
            'demo_link': '',
            'created_at': date(2026, 6, 20),
            'metrics': 'Pencarian Semantik Berbasis Dokumen',
            'featured': False,
            'skill_names': ['Python', 'RAG Pipelines', 'LLM Integration', 'NLP', 'Streamlit'],
        },
        {
            'title': 'AkadBot: Asisten Informasi Akademik Berbasis Semantic Retrieval',
            'slug': 'akadbot-academic-knowledge-retrieval-assistant',
            'domain_category': Project.DomainCategory.GENAI_RAG,
            'description': (
                'Chatbot informasi akademik untuk mahasiswa Universitas Putra Indonesia YPTK Padang yang '
                'memanfaatkan semantic similarity search pada basis pengetahuan kurikulum, administrasi, dan '
                'kalender perkuliahan untuk menjawab pertanyaan secara instan.'
            ),
            'github_link': 'https://github.com/MAHEZANOVRAYUDA/akadBot-',
            'demo_link': '',
            'created_at': date(2026, 6, 18),
            'metrics': 'Respon Instan Basis Pengetahuan',
            'featured': False,
            'skill_names': ['Python', 'Streamlit', 'NLP'],
        },
        {
            'title': 'Sistem Manajemen Presensi & Administrasi Berbasis Web',
            'slug': 'web-based-attendance-administration-system',
            'domain_category': Project.DomainCategory.FULLSTACK_MOBILE,
            'description': (
                'Aplikasi web manajemen absensi digital untuk pencatatan kehadiran harian terpusat, '
                'rekapitulasi data otomatis, dan pelaporan administrasi operasional.'
            ),
            'github_link': 'https://github.com/MAHEZANOVRAYUDA/absensi-web',
            'demo_link': '',
            'created_at': date(2026, 6, 11),
            'metrics': 'Pelacakan Presensi & Shift Terpusat',
            'featured': False,
            'skill_names': ['SQL', 'MySQL', 'PHP'],
        },
        {
            'title': 'Platform Analisis Sentimen Pelanggan Berbahasa Indonesia',
            'slug': 'indonesian-customer-sentiment-analysis-web-app',
            'domain_category': Project.DomainCategory.FULLSTACK_MOBILE,
            'description': (
                'Aplikasi web analisis sentimen ulasan pelanggan berbahasa Indonesia dengan arsitektur terpisah '
                'antara backend REST API Flask/Python, antarmuka responsif React, penyimpanan PostgreSQL, dan '
                'pipeline preprocessing teks NLP.'
            ),
            'github_link': 'https://github.com/MAHEZANOVRAYUDA/sentiment-analysis-website',
            'demo_link': '',
            'created_at': date(2026, 6, 2),
            'metrics': 'Klasifikasi Sentimen Multi-Kelas',
            'featured': False,
            'skill_names': ['Python', 'Flask', 'React', 'NLP', 'PostgreSQL', 'Docker'],
        },
        {
            'title': 'MahesElectronics: Aplikasi Mobile E-Commerce Lintas Platform',
            'slug': 'maheselectronics-cross-platform-ecommerce-mobile-app',
            'domain_category': Project.DomainCategory.FULLSTACK_MOBILE,
            'description': (
                'Aplikasi mobile katalog produk elektronik berbasis Flutter & Dart dengan navigasi modular, '
                'pengelolaan state keranjang belanja digital, dan antarmuka responsif untuk Android serta iOS.'
            ),
            'github_link': 'https://github.com/MAHEZANOVRAYUDA/mahesElectronics-flutter',
            'demo_link': '',
            'created_at': date(2026, 5, 28),
            'metrics': 'Arsitektur Flutter Modular',
            'featured': False,
            'skill_names': ['Flutter', 'JavaScript', 'VS Code'],
        },
        {
            'title': 'Kompilasi 7 Studi Kasus Terapan AI, ML & Deep Learning',
            'slug': 'multi-domain-ai-ml-deep-learning-case-studies',
            'domain_category': Project.DomainCategory.ML_ANALYTICS,
            'description': (
                'Koleksi tujuh proyek penyelesaian masalah nyata: analisis sentimen vaksin, prediksi harga '
                'aset kripto, augmentasi Deep Neural Network, deteksi spam email NLP, peramalan penjualan, '
                'prediksi harga emas, dan sistem rekomendasi hotel.'
            ),
            'github_link': 'https://github.com/MAHEZANOVRAYUDA/AI-ML_DL-Project-Portofolio',
            'demo_link': '',
            'created_at': date(2026, 5, 25),
            'metrics': '7 Studi Kasus ML/DL Terapan',
            'featured': False,
            'skill_names': ['Python', 'TensorFlow', 'Scikit-learn', 'NLP', 'Jupyter Notebook'],
        },
        {
            'title': 'Credit Risk Assessment & Scorecard Engine (ID/X Partners)',
            'slug': 'credit-risk-assessment-scorecard-idx',
            'domain_category': Project.DomainCategory.ML_ANALYTICS,
            'description': (
                'Pemodelan evaluasi risiko gagal bayar pinjaman pada 466.285 data historis dengan pembersihan '
                'data skala besar, feature engineering WoE & Information Value, serta Gradient Boosting '
                'Scorecard yang dideploy ke dashboard simulasi Streamlit.'
            ),
            'github_link': 'https://github.com/MAHEZANOVRAYUDA/credit-risk-analysis',
            'demo_link': '',
            'created_at': date(2026, 5, 15),
            'metrics': 'AUC-ROC 97.35% · Akurasi 97.86%',
            'featured': False,
            'skill_names': ['Python', 'Scikit-learn', 'XGBoost', 'Streamlit', 'Pandas'],
        },
        {
            'title': 'Aplikasi Prediksi Harga Properti & Analitik Real Estate',
            'slug': 'house-price-prediction-real-estate-analytics',
            'domain_category': Project.DomainCategory.ML_ANALYTICS,
            'description': (
                'Aplikasi estimasi harga properti instan berbasis regresi multivariat teroptimasi dan '
                'antarmuka Streamlit untuk mengeksplorasi pengaruh parameter fisik hunian terhadap nilai pasar.'
            ),
            'github_link': 'https://github.com/MAHEZANOVRAYUDA/Regression_HomePricingStreamlit',
            'demo_link': '',
            'created_at': date(2026, 5, 10),
            'metrics': 'Skor R² 0.88 Regresi Multivariat',
            'featured': False,
            'skill_names': ['Python', 'Scikit-learn', 'Streamlit', 'Pandas', 'Matplotlib'],
        },
        {
            'title': 'Klasifikasi Citra Biner Berbasis Deep Learning CNN',
            'slug': 'deep-learning-cnn-image-classification',
            'domain_category': Project.DomainCategory.CV_EDGE,
            'description': (
                'Model Convolutional Neural Network (TensorFlow & Keras) dengan blok konvolusi bertingkat, '
                'augmentasi citra otomatis, dan regularisasi dropout untuk menjaga generalisasi di data validasi.'
            ),
            'github_link': 'https://github.com/MAHEZANOVRAYUDA/CNN-for-prediction-cat-ot-dog',
            'demo_link': '',
            'created_at': date(2026, 4, 20),
            'metrics': '87%+ Akurasi Validasi',
            'featured': False,
            'skill_names': ['Python', 'TensorFlow', 'Keras', 'Jupyter Notebook'],
        },
        {
            'title': 'Benchmarking Model Prediksi Performa Akademik Siswa',
            'slug': 'student-performance-predictive-modeling-dibimbing',
            'domain_category': Project.DomainCategory.ML_ANALYTICS,
            'description': (
                'Studi komparasi sistematis algoritma klasifikasi dan regresi untuk memprediksi capaian nilai '
                'siswa berdasarkan faktor demografis dan aktivitas belajar.'
            ),
            'github_link': 'https://github.com/MAHEZANOVRAYUDA/DSF-dibimbing',
            'demo_link': '',
            'created_at': date(2026, 4, 15),
            'metrics': 'Benchmarking Multi-Algoritma',
            'featured': False,
            'skill_names': ['Python', 'Scikit-learn', 'Pandas', 'Jupyter Notebook'],
        },
        {
            'title': 'Suite Siklus Lengkap Machine Learning End-to-End',
            'slug': 'end-to-end-machine-learning-lifecycle-suite',
            'domain_category': Project.DomainCategory.ML_ANALYTICS,
            'description': (
                'Kumpulan implementasi siklus penuh ML mulai dari klasifikasi terstruktur, hyperparameter '
                'tuning, segmentasi pelanggan (K-Means/DBSCAN), hingga penanganan bias dan overfitting.'
            ),
            'github_link': 'https://github.com/MAHEZANOVRAYUDA/End-to-end-machine-learning',
            'demo_link': '',
            'created_at': date(2026, 4, 10),
            'metrics': 'Pipeline Supervised & Unsupervised',
            'featured': False,
            'skill_names': ['Python', 'Scikit-learn', 'Pandas', 'NumPy', 'Seaborn'],
        },
        {
            'title': 'Data Wrangling & Audit Analitik Transaksi Relasional',
            'slug': 'relational-data-wrangling-transactional-analytics',
            'domain_category': Project.DomainCategory.DATA_MLOPS,
            'description': (
                'Pembersihan, standardisasi, dan audit integritas data relasional multi-tabel (pelanggan, '
                'pesanan, produk, transaksi penjualan) guna menyiapkan dataset bersih siap analitik.'
            ),
            'github_link': 'https://github.com/MAHEZANOVRAYUDA/data_wragling',
            'demo_link': '',
            'created_at': date(2026, 3, 25),
            'metrics': 'Audit & Cleaning Multi-Tabel',
            'featured': False,
            'skill_names': ['Python', 'Pandas', 'Matplotlib', 'Seaborn', 'Jupyter Notebook'],
        },
    ]

    canonical_slugs = []
    for pdata in projects_data:
        skill_names = pdata.pop('skill_names')
        slug = pdata['slug']
        canonical_slugs.append(slug)
        proj, _ = Project.objects.update_or_create(slug=slug, defaults=pdata)
        proj.skills.set(_resolve_skills(skill_names, skill_map))

    Project.objects.exclude(slug__in=canonical_slugs).delete()

    return {
        'projects': Project.objects.count(),
        'publications': Publication.objects.count(),
        'experiences': Experience.objects.count(),
        'skills': Skill.objects.count(),
        'achievements': Achievement.objects.count(),
    }
