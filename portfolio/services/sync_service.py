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


def _ensure_skills(skill_specs: list[tuple[str, str]]) -> dict[str, Skill]:
    """Ensure skills exist using case-insensitive lookup to prevent duplicates."""
    existing_by_lower: dict[str, Skill] = {
        s.name.lower(): s for s in Skill.objects.all()
    }
    for name, category in skill_specs:
        key = name.lower()
        if key not in existing_by_lower:
            skill = Skill.objects.create(name=name, category=category)
            existing_by_lower[key] = skill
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
    profile.hero_title = 'AI Research Assistant | Data Scientist | Data Engineer'
    profile.location = 'Padang, Sumatera Barat, Indonesia'
    profile.github_url = 'https://github.com/MAHEZANOVRAYUDA'
    profile.linkedin_url = 'https://www.linkedin.com/in/mahezanovrayuda'
    if not profile.email:
        profile.email = 'mahezanovrayuda@gmail.com'
    profile.bio = (
        'Research Assistant di LPPM Universitas Putra Indonesia YPTK Padang dan penulis terpublikasi '
        'di Jurnal KomtekInfo (SINTA 3). Berfokus pada Computer Vision, Edge AI, Data Engineering '
        '(Medallion Lakehouse), Hybrid RAG, dan arsitektur ML siap produksi.'
    )
    profile.about_long = (
        'Saya adalah praktisi rekayasa perangkat lunak, Data Engineering, dan Applied AI yang berbasis di Padang, '
        'Sumatera Barat. Saat ini saya aktif sebagai Research Assistant di Lembaga Penelitian dan Pengabdian '
        'Masyarakat (LPPM) Universitas Putra Indonesia YPTK Padang, dengan fokus pada Software Engineering, '
        'Computer Vision (YOLOv8, Edge AI, Grad-CAM explainability), serta integrasi sensor IoT.\n\n'
        'Pada ranah publikasi ilmiah, saya telah menerbitkan dua artikel riset di Jurnal KomtekInfo (SINTA 3) '
        'mengenai optimasi deteksi objek mikro UAV (YOLOv8s + P2 + CBAM + Wise-IoU v3) dan evaluasi ketahanan '
        'klasifikasi lubang jalan di bawah degradasi fotometrik.\n\n'
        'Di sektor industri dan pemerintahan, saya menyelesaikan magang Data Center di Diskominfo Padang '
        '(analisis forensik 450.000+ log SSH, 213.000+ traffic Nginx, dan audit keamanan 75 kontrol), '
        'mengembangkan Credit Risk Scoring Engine 466k+ record bersama ID/X Partners x Rakamin Academy '
        '(Akurasi 97.86%, AUC 97.35%), serta aktif dalam program akselerasi talenta AI nasional di Digistar Club '
        'dan Indigo Telkom.'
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
                'Computer Vision, dan Rekayasa Data.'
            ),
            'ordering': 1,
        },
    )

    # 3. Skills
    skill_specs = [
        ('Python', Skill.Category.LANGUAGES),
        ('SQL', Skill.Category.LANGUAGES),
        ('Javascript', Skill.Category.LANGUAGES),
        ('php', Skill.Category.LANGUAGES),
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
        ('Matplotlib', Skill.Category.ML_AI),
        ('Seaborn', Skill.Category.ML_AI),
        ('Jupyter notebook', Skill.Category.ML_AI),
        ('DuckDB', Skill.Category.CLOUD_DEVOPS),
        ('PostgreSQL', Skill.Category.CLOUD_DEVOPS),
        ('MySQL', Skill.Category.CLOUD_DEVOPS),
        ('Docker', Skill.Category.CLOUD_DEVOPS),
        ('Git & GitHub', Skill.Category.CLOUD_DEVOPS),
        ('Vercel', Skill.Category.CLOUD_DEVOPS),
        ('VS Code', Skill.Category.CLOUD_DEVOPS),
    ]
    skill_map = _ensure_skills(skill_specs)

    # 4. Experiences (8 verified entries)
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
            'description': 'Bertanggung jawab dalam riset terapan dan implementasi sistem cerdas di LPPM UPI YPTK Padang.',
            'highlights': (
                'Melaksanakan rekayasa perangkat lunak dan arsitektur sistem berbasis AI/ML, Computer Vision, dan IoT.\n'
                'Menulis dan mempublikasikan 2 artikel ilmiah peer-reviewed di Jurnal KomtekInfo (SINTA 3) terkait deteksi objek mikro UAV (YOLOv8s-P2-CBAM-WIoU) dan keandalan peta saliensi Grad-CAM.\n'
                'Merancang sistem mitigasi bencana berbasis Edge AI (Raspberry Pi 5 + Hailo NPU) dan Web-GIS offline-first.'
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
                'Menganalisis 213.000+ web request Nginx untuk mengidentifikasi vulnerability scanning, SQLi probing, dan credential harvesting.\n'
                'Merumuskan mitigasi terapan (Fail2Ban, SSH key-based auth, IP whitelisting) dan audit keamanan 75 kontrol pada aplikasi web.'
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
            'description': 'Mengembangkan Credit Scoring Engine berbasis Machine Learning untuk meminimalkan potensi gagal bayar perusahaan multifinance.',
            'highlights': (
                'Membersihkan dataset 466.285 riwayat pinjaman (75 fitur), menangani missing value >40% dan ketidakseimbangan kelas.\n'
                'Mengevaluasi Logistic Regression, Random Forest, dan Gradient Boosting dengan capaian Akurasi 97.86% dan AUC 97.35%.\n'
                'Men-deploy aplikasi simulasi penilaian risiko kredit interaktif berbasis Streamlit beserta Early Warning System.'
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
            'description': 'Komunitas akselerasi talenta digital nasional Telkom Indonesia pada pilar AI Ecosystem & Infrastructure.',
            'highlights': (
                'Aktif dalam program DigiConnect, DigiCourse, dan DigiLearn untuk pendalaman arsitektur AI dan cloud-native infrastructure.\n'
                'Berkolaborasi dengan mentor industri pada perancangan arsitektur pipeline AI/ML siap produksi.'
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
            'description': 'Program akselerasi talenta AI nasional Indigo Telkom berfokus pada Generative AI dan infrastruktur komputasi skala besar.',
            'highlights': (
                'Menyelesaikan spesialisasi Alibaba Cloud untuk Generative AI, Model Studio Fundamentals, dan Alibaba Cloud Native for AI (PAI).\n'
                'Mempelajari GPU-accelerated computing dan implementasi bertanggung jawab solusi AI enterprise.'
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
                'Menjalankan supervisi tata kelola organisasi serta kepatuhan program kerja di UKM IT Cybernetix.\n'
                'Berkontribusi dalam pengembangan backend, pembinaan pemrograman anggota baru, dan kegiatan teknis IT kampus.'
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
            'description': 'Pelatihan intensif Data Engineering berfokus pada pembangunan pipeline streaming & batch skala industri.',
            'highlights': (
                'Praktik orkestrasi data, ingestion real-time dengan Apache Kafka, dan containerization berbasis Docker.\n'
                'Menyelesaikan proyek akhir arsitektur pipeline data dan integrasi data warehouse.'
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
            'description': 'Program pelatihan intensif kurikulum Data Science dan Machine Learning bersertifikasi industri.',
            'highlights': (
                'Menguasai siklus penuh data science: akuisisi data, EDA, feature engineering, pemodelan prediktif, dan evaluasi metrik.\n'
                'Membangun proyek analisis data dan model klasifikasi menggunakan Python, Pandas, dan Scikit-Learn.'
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

    # 5. Verified Peer-Reviewed Publications (Jurnal KomtekInfo + Crossref DOI)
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
                'Mengevaluasi trade-off presisi–recall pada arsitektur YOLOv8s yang dimodifikasi dengan '
                'lapisan deteksi resolusi tinggi P2 (stride 4), modul atensi CBAM, dan fungsi kerugian '
                'Wise-IoU v3 untuk deteksi objek mikro pada citra udara UAV (VisDrone2019-DET).'
            ),
            'index_badge': 'SINTA 3 · Jurnal KomtekInfo',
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
                'Menyelidiki keandalan peta saliensi Grad-CAM melalui uji pengacakan parameter model '
                '(Spearman randomization check) serta menganalisis perilaku galat lintas stratum luminansi '
                'pada klasifikasi kerusakan lubang jalan berbasis CNN ringan.'
            ),
            'index_badge': 'SINTA 3 · Jurnal KomtekInfo',
            'is_featured': True,
            'ordering': 2,
        },
    ]
    for pub_item in publications_data:
        Publication.objects.update_or_create(
            doi=pub_item['doi'],
            defaults=pub_item,
        )

    # 6. Achievements (remove AI-slop astronomi)
    Achievement.objects.filter(title__icontains='astronomi').delete()
    achievements_data = [
        {
            'title': '2 Publikasi Ilmiah Peer-Reviewed (Jurnal KomtekInfo)',
            'organization': 'Jurnal KomtekInfo · LPPM UPI YPTK Padang',
            'kind': Achievement.Kind.PROJECT,
            'date': date(2026, 11, 9),
            'highlight': 'SINTA 3 · 2 DOI Terindeks Crossref',
            'description': (
                'Menerbitkan 2 artikel penelitian Computer Vision di Jurnal KomtekInfo mengenai modifikasi '
                'YOLOv8s-P2-CBAM-WIoU v3 untuk objek mikro UAV (10.35134/komtekinfo.v10i4.720) dan evaluasi '
                'keandalan Grad-CAM lintas luminansi (10.35134/komtekinfo.v11i3.721).'
            ),
            'link': 'https://doi.org/10.35134/komtekinfo.v10i4.720',
            'is_featured': True,
            'ordering': 1,
        },
        {
            'title': 'Data Center Infrastructure & Forensic Security Audit',
            'organization': 'Dinas Komunikasi dan Informatika (Diskominfo Padang)',
            'kind': Achievement.Kind.PROJECT,
            'date': date(2026, 6, 25),
            'highlight': '450k+ Log Forensics & 75 Controls Audit',
            'description': (
                'Analisis forensik 450k+ log SSH dan 213k+ traffic Nginx, memetakan serangan botnet dari '
                '872+ threat actor, serta audit keamanan penuh 75 kontrol aplikasi web.'
            ),
            'link': 'https://www.linkedin.com/in/mahezanovrayuda',
            'is_featured': True,
            'ordering': 2,
        },
        {
            'title': 'Data Scientist Virtual Internship',
            'organization': 'ID/X Partners x Rakamin Academy',
            'kind': Achievement.Kind.PROJECT,
            'date': date(2026, 3, 31),
            'highlight': 'Akurasi 97.86% · AUC-ROC 97.35%',
            'description': (
                'Menyelesaikan pemodelan risiko kredit end-to-end pada 466k+ catatan pinjaman, feature '
                'engineering WoE/IV, model Gradient Boosting, dan deployment Streamlit interaktif.'
            ),
            'link': 'https://github.com/MAHEZANOVRAYUDA/credit-risk-analysis',
            'is_featured': True,
            'ordering': 3,
        },
        {
            'title': '21+ Repositori Proyek AI, Riset & Data di GitHub',
            'organization': 'GitHub Open Source (@MAHEZANOVRAYUDA)',
            'kind': Achievement.Kind.PROJECT,
            'date': date(2026, 12, 10),
            'highlight': '21+ Repositori Terverifikasi',
            'description': (
                'Mengembangkan 21+ sistem rekayasa perangkat lunak dan riset terapan meliputi Edge AI, '
                'Computer Vision, Medallion Lakehouse, Hybrid RAG, Prescriptive ML, hingga Mobile Engineering.'
            ),
            'link': 'https://github.com/MAHEZANOVRAYUDA',
            'is_featured': True,
            'ordering': 4,
        },
    ]
    Achievement.objects.filter(title__icontains='15+ Repositori').delete()
    for ach_item in achievements_data:
        Achievement.objects.update_or_create(
            title=ach_item['title'],
            defaults=ach_item,
        )

    # 7. Canonical 21 GitHub Projects (15 existing incl. legacy Sitinjau Lauik + 6 new flagships)
    projects_data = [
        # --- 6 NEW FLAGSHIPS (Oct - Dec 2026) ---
        {
            'title': 'AeroGuard Galodo: Offline-First Edge-AI & Web-GIS Disaster Rapid Assessment',
            'slug': 'aeroguard-galodo',
            'domain_category': Project.DomainCategory.CV_EDGE,
            'description': (
                'Sistem pemetaan spasial cepat dan deteksi perubahan bencana banjir bandang (galodo) serta '
                'tanah longsor di Sumatera Barat berbasis citra drone dan Raspberry Pi 5 + Hailo NPU secara '
                '100% offline-first. Mengintegrasikan undistortion & georeferencing UTM 47S, segmentasi ONNX, '
                'serta dashboard Web-GIS React + MapLibre GL JS + PMTiles.'
            ),
            'github_link': 'https://github.com/MAHEZANOVRAYUDA/aeroguard-galodo',
            'demo_link': '',
            'created_at': date(2026, 12, 10),
            'metrics': 'Edge-AI Drone + RPi 5 Hailo NPU',
            'featured': True,
            'skill_names': ['Python', 'FastAPI', 'ONNX', 'React', 'Docker'],
        },
        {
            'title': 'AETHER-DC: Autonomous Green AI Data Center Lakehouse & Self-Healing MLOps',
            'slug': 'aether-dc-greenops-ai',
            'domain_category': Project.DomainCategory.DATA_MLOPS,
            'description': (
                'Platform telemetri Green AI Data Center otonom dengan arsitektur Streaming Medallion Lakehouse '
                '(DuckDB + Redpanda Kafka-compatible) dan self-healing MLOps. Memantau thermal & PUE real-time, '
                'mendeteksi covariate drift (PSI), shadow routing (<7ms hot-swap) berbasis LightGBM, '
                'serta metrik Prometheus + FastAPI + Finnova Streamlit UI.'
            ),
            'github_link': 'https://github.com/MAHEZANOVRAYUDA/AETHER-DC-GreenOps-AI',
            'demo_link': 'https://aether-dc-greenops-ai.streamlit.app/',
            'created_at': date(2026, 11, 1),
            'metrics': '4.2ms LightGBM · 26/26 Pytest',
            'featured': True,
            'skill_names': ['Python', 'DuckDB', 'FastAPI', 'LightGBM', 'Streamlit', 'Docker'],
        },
        {
            'title': 'Photometric Robustness Evaluation for Lightweight Pothole Classification',
            'slug': 'pothole-classification-photometric-robustness',
            'domain_category': Project.DomainCategory.CV_EDGE,
            'description': (
                'Riset evaluasi ketahanan model CNN ringan (MobileNetV3-Large & EfficientNet-B0) berbasis '
                'augmentasi iluminasi sintetis untuk klasifikasi lubang jalan di bawah degradasi fotometrik. '
                'Menerapkan protokol Zero-Data-Leakage v2.1 across 110 runs serta validasi keandalan Grad-CAM '
                'dengan uji Spearman parameter randomization.'
            ),
            'github_link': 'https://github.com/MAHEZANOVRAYUDA/pothole-classification-photometric-robustness',
            'demo_link': '',
            'created_at': date(2026, 11, 1),
            'metrics': '129.83 FPS MobileNetV3 · 110 Runs',
            'featured': True,
            'skill_names': ['Python', 'PyTorch', 'Jupyter notebook'],
        },
        {
            'title': 'YOLOv8s-P2-CBAM-WIoU: Micro Object Detection Optimization on UAV Imagery',
            'slug': 'yolov8s-p2-cbam-wiou-uav-micro-object-detection',
            'domain_category': Project.DomainCategory.CV_EDGE,
            'description': (
                'Studi ablasi deteksi objek mikro pada citra udara UAV (VisDrone2019-DET) dengan mengintegrasikan '
                'P2 High-Resolution Detection Layer (stride 4), CBAM Attention, dan Wise-IoU v3 loss. '
                'Tervalidasi melalui Paired Bootstrap Resampling (B=1.000), Foreground Activation Ratio, '
                'dan benchmark latensi per-frame.'
            ),
            'github_link': 'https://github.com/MAHEZANOVRAYUDA/Optimasi-Deteksi-Objek-Kecil-pada-Citra-UAV-Menggunakan-YOLOv8-dengan-P2-CBAM-dan-Wise-IoU-Loss',
            'demo_link': '',
            'created_at': date(2026, 11, 1),
            'metrics': '30.5 FPS · mAP_small 14.16%',
            'featured': True,
            'skill_names': ['Python', 'PyTorch', 'YOLOv8', 'Jupyter notebook'],
        },
        {
            'title': 'Telco Retention Decision Engine: Causal Uplift & Prescriptive Optimization',
            'slug': 'telco-retention-decision-engine',
            'domain_category': Project.DomainCategory.ML_ANALYTICS,
            'description': (
                'Platform Next-Best-Action preskriptif untuk retensi pelanggan telekomunikasi yang memadukan '
                'DuckDB Lakehouse, pemodelan Multi-Treatment CATE Uplift, optimisasi alokasi anggaran berbasis '
                'SciPy HiGHS MILP Knapsack, Pydantic v2 Agentic API, dan konsol interaktif Streamlit.'
            ),
            'github_link': 'https://github.com/MAHEZANOVRAYUDA/telco-retention-decision-engine',
            'demo_link': 'https://telco-retention-decision-engine-maheza.streamlit.app/',
            'created_at': date(2026, 10, 31),
            'metrics': '223.5 MB RSS · 17/17 Tests',
            'featured': True,
            'skill_names': ['Python', 'DuckDB', 'FastAPI', 'Streamlit', 'Pandas', 'Scikit-learn'],
        },
        {
            'title': 'ApexFin AI: Audit-Ready Financial Intelligence Hybrid RAG Engine',
            'slug': 'apexfin-ai',
            'domain_category': Project.DomainCategory.GENAI_RAG,
            'description': (
                'Platform Financial Intelligence otonom berbasis Two-Stage Hybrid RAG (Dense Vector Qdrant + '
                'Sparse BM25Plus) untuk analisis dokumen laporan keuangan korporasi (SEC Form 10-K/10-Q). '
                'Dilengkapi deteksi halusinasi numerik (100% Numerical Faithfulness), streaming SSE FastAPI, '
                'inferensi Groq LPU + fallback Gemini, dan 79 automated tests.'
            ),
            'github_link': 'https://github.com/MAHEZANOVRAYUDA/apexfin-ai',
            'demo_link': '',
            'created_at': date(2026, 10, 29),
            'metrics': '100% Hit@5 & Faithfulness · 79 Tests',
            'featured': True,
            'skill_names': ['Python', 'FastAPI', 'Qdrant', 'RAG Pipelines', 'LLM Integration', 'NLP'],
        },
        # --- 15 EXISTING CANONICAL PROJECTS ---
        {
            'title': 'Modern AI & Data Engineering Portfolio Web App',
            'slug': 'modern-ai-data-engineering-portfolio-web-app',
            'domain_category': Project.DomainCategory.FULLSTACK_MOBILE,
            'description': (
                'Situs web portofolio profesional berarsitektur modern dengan standar Craftsman UI, WCAG 2.1 AA, '
                'dan Vercel Edge Caching. Dibangun dengan Django 5, PostgreSQL Neon, Tailwind CSS v4, CDN Cloudinary, '
                'serta REST API berstandar RFC 7807.'
            ),
            'github_link': 'https://github.com/MAHEZANOVRAYUDA/portofolio-maheza-novrayuda',
            'demo_link': 'https://portofolio-maheza-novrayuda.vercel.app',
            'created_at': date(2026, 9, 6),
            'metrics': 'Production Edge Serverless',
            'featured': False,
            'skill_names': ['Python', 'Django', 'PostgreSQL', 'Vercel', 'Git & GitHub'],
        },
        {
            'title': 'Computer Vision Sitinjau Lauik: Intelligent Traffic Monitoring',
            'slug': 'computer-vision-sitinjau-lauik',
            'domain_category': Project.DomainCategory.CV_EDGE,
            'description': (
                'Sistem pemantauan lalu lintas pintar berbasis Computer Vision untuk mendeteksi, menghitung, '
                'dan menganalisis volume kendaraan di jalur ekstrem Sitinjau Lauik secara real-time dengan '
                'YOLOv8, containerization Docker, dan dashboard analitik.'
            ),
            'github_link': 'https://github.com/MAHEZANOVRAYUDA/Computer-Vision-Sitinjau-Lauik',
            'demo_link': '',
            'created_at': date(2026, 8, 30),
            'metrics': 'Real-time 30+ FPS YOLOv8',
            'featured': False,
            'skill_names': ['Python', 'YOLOv8', 'TensorFlow', 'Docker', 'Jupyter notebook'],
        },
        {
            'title': 'Olist E-Commerce End-to-End Data Pipeline & Analytics',
            'slug': 'olist-e-commerce-data-engineering-project',
            'domain_category': Project.DomainCategory.DATA_MLOPS,
            'description': (
                'Pipeline Data Engineering komprehensif untuk dataset Olist Brazilian E-Commerce. Memproses '
                '100k+ records transaksi dari 9 tabel relasional menjadi star schema data warehouse di PostgreSQL '
                'dengan orkestrasi otomatis dan dashboard performa bisnis.'
            ),
            'github_link': 'https://github.com/MAHEZANOVRAYUDA/Olist-E-Commerce-Data-Engineering-Project',
            'demo_link': '',
            'created_at': date(2026, 8, 4),
            'metrics': '100k+ Records (9 Tables ETL)',
            'featured': False,
            'skill_names': ['Python', 'SQL', 'PostgreSQL', 'Pandas', 'Docker'],
        },
        {
            'title': 'RAG Enterprise Banking Assistant (Bank Central Asia)',
            'slug': 'rag-enterprise-banking-assistant-bca',
            'domain_category': Project.DomainCategory.GENAI_RAG,
            'description': (
                'Sistem chatbot Retrieval-Augmented Generation (RAG) yang terhubung ke dokumen regulasi dan '
                'produk perbankan menggunakan semantic embedding, TiDB vector DB, dan LLM Ollama untuk jawaban kontekstual.'
            ),
            'github_link': 'https://github.com/MAHEZANOVRAYUDA/RAG-BCA',
            'demo_link': '',
            'created_at': date(2026, 6, 20),
            'metrics': 'Semantic Context Retrieval',
            'featured': False,
            'skill_names': ['Python', 'RAG Pipelines', 'LLM Integration', 'NLP', 'Streamlit'],
        },
        {
            'title': 'AkadBot: Academic Knowledge Retrieval Assistant',
            'slug': 'akadbot-academic-knowledge-retrieval-assistant',
            'domain_category': Project.DomainCategory.GENAI_RAG,
            'description': (
                'Chatbot informasi akademik cerdas untuk mahasiswa Universitas Putra Indonesia YPTK Padang '
                'berbasis retrieval semantic similarity pada basis pengetahuan kurikulum dan kalender perkuliahan.'
            ),
            'github_link': 'https://github.com/MAHEZANOVRAYUDA/akadBot-',
            'demo_link': '',
            'created_at': date(2026, 6, 18),
            'metrics': 'Instant Academic FAQ & Query',
            'featured': False,
            'skill_names': ['Python', 'Streamlit', 'NLP'],
        },
        {
            'title': 'Web-Based Attendance & Administration Management System',
            'slug': 'web-based-attendance-administration-system',
            'domain_category': Project.DomainCategory.FULLSTACK_MOBILE,
            'description': (
                'Aplikasi manajemen absensi dan pencatatan presensi digital berbasis web untuk monitoring '
                'kehadiran harian terpusat, rekapitulasi otomatis, dan pelaporan administrasi.'
            ),
            'github_link': 'https://github.com/MAHEZANOVRAYUDA/absensi-web',
            'demo_link': '',
            'created_at': date(2026, 6, 11),
            'metrics': 'Digital Attendance & Shift Tracking',
            'featured': False,
            'skill_names': ['SQL', 'MySQL', 'php'],
        },
        {
            'title': 'Indonesian Customer Sentiment Analysis Web App',
            'slug': 'indonesian-customer-sentiment-analysis-web-app',
            'domain_category': Project.DomainCategory.FULLSTACK_MOBILE,
            'description': (
                'Platform analisis sentimen berbasis web untuk ulasan pelanggan berbahasa Indonesia dengan '
                'arsitektur decoupled backend Flask/Python, antarmuka React, basis data PostgreSQL, serta NLP preprocessing.'
            ),
            'github_link': 'https://github.com/MAHEZANOVRAYUDA/sentiment-analysis-website',
            'demo_link': '',
            'created_at': date(2026, 6, 2),
            'metrics': 'Multi-Class Sentiment Classification',
            'featured': False,
            'skill_names': ['Python', 'Flask', 'React', 'NLP', 'PostgreSQL', 'Docker'],
        },
        {
            'title': 'MahesElectronics: Cross-Platform E-Commerce Mobile App',
            'slug': 'maheselectronics-cross-platform-ecommerce-mobile-app',
            'domain_category': Project.DomainCategory.FULLSTACK_MOBILE,
            'description': (
                'Aplikasi mobile e-commerce katalog elektronik berbasis Flutter & Dart dengan antarmuka responsif, '
                'navigasi modular, katalog produk dinamis, dan keranjang belanja digital.'
            ),
            'github_link': 'https://github.com/MAHEZANOVRAYUDA/mahesElectronics-flutter',
            'demo_link': '',
            'created_at': date(2026, 5, 28),
            'metrics': 'Modular Flutter State Management',
            'featured': False,
            'skill_names': ['Flutter', 'Javascript', 'VS Code'],
        },
        {
            'title': 'Multi-Domain AI, ML & Deep Learning Case Studies',
            'slug': 'multi-domain-ai-ml-deep-learning-case-studies',
            'domain_category': Project.DomainCategory.ML_ANALYTICS,
            'description': (
                'Kompilasi 7 studi kasus terapan: Analisis Sentimen Vaksin, Prediksi Harga Kripto, Augmentasi DNN, '
                'Deteksi Spam Email NLP, Prediksi Penjualan, Prediksi Harga Emas, serta Sistem Rekomendasi Hotel.'
            ),
            'github_link': 'https://github.com/MAHEZANOVRAYUDA/AI-ML_DL-Project-Portofolio',
            'demo_link': '',
            'created_at': date(2026, 5, 25),
            'metrics': '7 Specialized ML/DL Case Studies',
            'featured': False,
            'skill_names': ['Python', 'TensorFlow', 'Scikit-learn', 'NLP', 'Jupyter notebook'],
        },
        {
            'title': 'Credit Risk Assessment & Scorecard (ID/X Partners)',
            'slug': 'credit-risk-assessment-scorecard-idx',
            'domain_category': Project.DomainCategory.ML_ANALYTICS,
            'description': (
                'Proyek Virtual Internship Data Scientist di ID/X Partners. Pemodelan evaluasi risiko kredit pada '
                '466k+ data pinjaman historis dengan feature engineering WoE & IV serta Gradient Boosting Scorecard.'
            ),
            'github_link': 'https://github.com/MAHEZANOVRAYUDA/credit-risk-analysis',
            'demo_link': '',
            'created_at': date(2026, 5, 15),
            'metrics': 'AUC-ROC 97.35% · Akurasi 97.86%',
            'featured': False,
            'skill_names': ['Python', 'Scikit-learn', 'XGBoost', 'Streamlit', 'Pandas'],
        },
        {
            'title': 'House Price Prediction & Real Estate Analytics App',
            'slug': 'house-price-prediction-real-estate-analytics',
            'domain_category': Project.DomainCategory.ML_ANALYTICS,
            'description': (
                'Aplikasi prediksi harga properti interaktif menggunakan regresi multivariat teroptimasi dan '
                'dashboard Streamlit untuk estimasi harga pasar instan berdasarkan fitur hunian.'
            ),
            'github_link': 'https://github.com/MAHEZANOVRAYUDA/Regression_HomePricingStreamlit',
            'demo_link': '',
            'created_at': date(2026, 5, 10),
            'metrics': 'R² Score 0.88 Regression',
            'featured': False,
            'skill_names': ['Python', 'Scikit-learn', 'Streamlit', 'Pandas', 'Matplotlib'],
        },
        {
            'title': 'Deep Learning CNN Image Classification',
            'slug': 'deep-learning-cnn-image-classification',
            'domain_category': Project.DomainCategory.CV_EDGE,
            'description': (
                'Model Computer Vision klasifikasi citra biner berbasis Convolutional Neural Network (TensorFlow & Keras) '
                'dengan augmentasi citra dan regularisasi dropout untuk mengurangi overfitting.'
            ),
            'github_link': 'https://github.com/MAHEZANOVRAYUDA/CNN-for-prediction-cat-ot-dog',
            'demo_link': '',
            'created_at': date(2026, 4, 20),
            'metrics': '87%+ Validation Accuracy',
            'featured': False,
            'skill_names': ['Python', 'TensorFlow', 'Keras', 'Jupyter notebook'],
        },
        {
            'title': 'Student Performance Predictive Modeling (Dibimbing.id)',
            'slug': 'student-performance-predictive-modeling-dibimbing',
            'domain_category': Project.DomainCategory.ML_ANALYTICS,
            'description': (
                'Proyek benchmarking algoritma klasifikasi dan regresi pada kursus intensif Data Science Framework '
                'Dibimbing.id untuk memprediksi performa akademik siswa.'
            ),
            'github_link': 'https://github.com/MAHEZANOVRAYUDA/DSF-dibimbing',
            'demo_link': '',
            'created_at': date(2026, 4, 15),
            'metrics': 'Algorithm Benchmarking',
            'featured': False,
            'skill_names': ['Python', 'Scikit-learn', 'Pandas', 'Jupyter notebook'],
        },
        {
            'title': 'End-to-End Machine Learning Lifecycle Suite',
            'slug': 'end-to-end-machine-learning-lifecycle-suite',
            'domain_category': Project.DomainCategory.ML_ANALYTICS,
            'description': (
                'Kumpulan modul implementasi machine learning end-to-end: klasifikasi, hyperparameter tuning, '
                'segmentasi klaster pelanggan (K-Means/DBSCAN), serta mitigasi bias dan overfitting.'
            ),
            'github_link': 'https://github.com/MAHEZANOVRAYUDA/End-to-end-machine-learning',
            'demo_link': '',
            'created_at': date(2026, 4, 10),
            'metrics': 'Comprehensive ML Pipelines',
            'featured': False,
            'skill_names': ['Python', 'Scikit-learn', 'Pandas', 'NumPy', 'Seaborn'],
        },
        {
            'title': 'Relational Data Wrangling & Transactional Analytics',
            'slug': 'relational-data-wrangling-transactional-analytics',
            'domain_category': Project.DomainCategory.DATA_MLOPS,
            'description': (
                'Pembersihan, transformasi, dan audit data relasional multi-tabel (customers, orders, products, sales) '
                'menghasilkan dataset bersih siap analitik serta visualisasi distribusi transaksi.'
            ),
            'github_link': 'https://github.com/MAHEZANOVRAYUDA/data_wragling',
            'demo_link': '',
            'created_at': date(2026, 3, 25),
            'metrics': 'Multi-Table Relational Cleaning',
            'featured': False,
            'skill_names': ['Python', 'Pandas', 'Matplotlib', 'Seaborn', 'Jupyter notebook'],
        },
    ]

    canonical_slugs = []
    for pdata in projects_data:
        skill_names = pdata.pop('skill_names')
        slug = pdata['slug']
        canonical_slugs.append(slug)
        proj, _ = Project.objects.update_or_create(slug=slug, defaults=pdata)
        proj.skills.set(_resolve_skills(skill_names, skill_map))

    # Remove only stale duplicates not in canonical list (keep safety check)
    Project.objects.exclude(slug__in=canonical_slugs).delete()

    return {
        'projects': Project.objects.count(),
        'publications': Publication.objects.count(),
        'experiences': Experience.objects.count(),
        'skills': Skill.objects.count(),
        'achievements': Achievement.objects.count(),
    }
