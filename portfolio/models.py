from django.db import models
from django.core.exceptions import ValidationError
from django.core.validators import FileExtensionValidator
from django.urls import reverse
from django.utils.text import slugify

from .validators import (
    SAFE_CERTIFICATE_EXTENSIONS,
    SAFE_DOCUMENT_EXTENSIONS,
    SAFE_IMAGE_EXTENSIONS,
    validate_document_file_size,
    validate_icon_file_size,
    validate_image_file_size,
)


def _generate_unique_slug(model_cls, source_text: str, instance_pk=None, max_length: int = 220) -> str:
    """Generate a unique slug for a model instance without colliding on existing rows."""
    base_slug = slugify(source_text)[: max_length - 12] or 'item'
    slug = base_slug
    counter = 1
    while model_cls.objects.filter(slug=slug).exclude(pk=instance_pk).exists():
        slug = f'{base_slug}-{counter}'
        counter += 1
    return slug


class Skill(models.Model):
    class Category(models.TextChoices):
        LANGUAGES = 'Languages', 'Languages'
        FRAMEWORKS = 'Frameworks', 'Frameworks'
        ML_AI = 'ML/AI Tools', 'ML/AI Tools'
        CLOUD_DEVOPS = 'Cloud/DevOps', 'Cloud/DevOps'

    name = models.CharField(max_length=100)
    icon = models.ImageField(
        upload_to='skills/',
        blank=True,
        null=True,
        validators=[FileExtensionValidator(SAFE_IMAGE_EXTENSIONS), validate_icon_file_size],
    )
    category = models.CharField(
        max_length=20,
        choices=Category.choices,
    )

    class Meta:
        ordering = ['category', 'name']

    def __str__(self):
        return f'{self.name} ({self.category})'


class Project(models.Model):
    class DomainCategory(models.TextChoices):
        CV_EDGE = 'cv_edge', 'Computer Vision & Edge AI'
        DATA_MLOPS = 'data_mlops', 'Data Engineering & MLOps'
        GENAI_RAG = 'genai_rag', 'Generative AI & RAG'
        ML_ANALYTICS = 'ml_analytics', 'ML & Predictive Analytics'
        FULLSTACK_MOBILE = 'fullstack_mobile', 'Full-Stack & Mobile'

    title = models.CharField(max_length=200)
    slug = models.SlugField(max_length=220, unique=True, blank=True)
    domain_category = models.CharField(
        max_length=30,
        choices=DomainCategory.choices,
        default=DomainCategory.ML_ANALYTICS,
        db_index=True,
    )
    description = models.TextField()
    image = models.ImageField(
        upload_to='projects/',
        blank=True,
        validators=[FileExtensionValidator(SAFE_IMAGE_EXTENSIONS), validate_image_file_size],
    )
    github_link = models.URLField(blank=True, null=True)
    demo_link = models.URLField(blank=True, null=True)
    created_at = models.DateField(db_index=True)
    metrics = models.CharField(
        max_length=100,
        help_text='Contoh: "Accuracy 95%", "F1 0.89", dll.',
        blank=True,
        null=True,
    )
    featured = models.BooleanField(
        default=False,
        db_index=True,
        help_text='Tandai jika project ini ingin ditampilkan sebagai highlight.',
    )
    skills = models.ManyToManyField(Skill, related_name='projects', blank=True)
    document = models.FileField(
        upload_to='documents/',
        blank=True,
        null=True,
        help_text='Upload PDF atau dokumen terkait project.',
        validators=[FileExtensionValidator(SAFE_DOCUMENT_EXTENSIONS), validate_document_file_size],
    )

    @property
    def preview_image_url(self):
        if self.image:
            return self.image.url
        # If no image uploaded, use GitHub OpenGraph repository card
        if self.github_link and 'github.com/' in self.github_link:
            cleaned = self.github_link.split('github.com/')[-1].strip('/').split('/')
            if len(cleaned) >= 2:
                owner, repo = cleaned[0], cleaned[1]
                repo = repo.split('.')[0]
                return f"https://opengraph.githubassets.com/1/{owner}/{repo}"
        return f"https://opengraph.githubassets.com/1/MAHEZANOVRAYUDA/{self.slug or 'project'}"

    class Meta:
        ordering = ['-created_at']

    def __str__(self):
        return self.title

    def get_absolute_url(self):
        return reverse('portfolio:project_detail', kwargs={'slug': self.slug})

    def save(self, *args, **kwargs):
        if not self.slug:
            self.slug = _generate_unique_slug(Project, self.title, self.pk, max_length=220)
        super().save(*args, **kwargs)


class Profile(models.Model):
    # Identitas utama
    name = models.CharField(max_length=150)
    hero_title = models.CharField(
        max_length=150,
        help_text='Contoh: "AI Engineer & Data Enthusiast"',
    )
    bio = models.TextField(
        help_text='Ringkasan singkat (3–5 kalimat) tentang diri Anda.',
    )
    about_long = models.TextField(
        blank=True,
        help_text='Versi lebih panjang untuk halaman About (boleh kosong dulu).',
    )
    location = models.CharField(max_length=150, blank=True)
    avatar = models.ImageField(
        upload_to='avatars/',
        blank=True,
        null=True,
        help_text='Foto profil / avatar.',
        validators=[FileExtensionValidator(SAFE_IMAGE_EXTENSIONS), validate_image_file_size],
    )

    # Kontak & sosial
    email = models.EmailField(blank=True)
    phone = models.CharField(max_length=50, blank=True)
    github_url = models.URLField(blank=True)
    linkedin_url = models.URLField(blank=True)
    instagram_url = models.URLField(blank=True)
    portfolio_url = models.URLField(
        blank=True,
        help_text='Jika ada personal domain lain.',
    )
    resume_link = models.URLField(blank=True, null=True)

    @property
    def avatar_optimized_url(self):
        if self.avatar:
            url = self.avatar.url
            if 'cloudinary.com' in url and '/upload/' in url:
                # Cloudinary auto face crop, 400x400 sharp retina, auto quality and format
                return url.replace('/upload/', '/upload/c_fill,w_400,h_400,g_face,q_auto,f_auto/')
            return url
        if self.github_url and 'github.com/' in self.github_url:
            username = self.github_url.rstrip('/').split('/')[-1]
            return f"https://github.com/{username}.png?size=400"
        return "https://github.com/MAHEZANOVRAYUDA.png?size=400"

    @property
    def avatar_thumb_url(self):
        if self.avatar:
            url = self.avatar.url
            if 'cloudinary.com' in url and '/upload/' in url:
                return url.replace('/upload/', '/upload/c_fill,w_120,h_120,g_face,q_auto,f_auto/')
            return url
        return self.avatar_optimized_url

    class Meta:
        verbose_name = 'Profile'
        verbose_name_plural = 'Profile'

    def clean(self):
        # Singleton: hanya boleh 1 instance
        if not self.pk and Profile.objects.exists():
            raise ValidationError('Hanya boleh ada satu Profile.')

    def save(self, *args, **kwargs):
        self.full_clean()
        return super().save(*args, **kwargs)

    def __str__(self):
        return self.name


class ContactMessage(models.Model):
    name = models.CharField(max_length=150)
    email = models.EmailField()
    subject = models.CharField(max_length=200, blank=True)
    message = models.TextField()
    created_at = models.DateTimeField(auto_now_add=True)
    is_read = models.BooleanField(default=False)

    class Meta:
        ordering = ['-created_at']

    def __str__(self):
        return f'{self.name} - {self.subject or "No subject"}'


class Achievement(models.Model):
    class Kind(models.TextChoices):
        AWARD = 'award', 'Award / Penghargaan'
        COMPETITION = 'competition', 'Kompetisi'
        CERTIFICATION = 'certification', 'Sertifikasi'
        PROJECT = 'project', 'Project Highlight'
        OTHER = 'other', 'Lainnya'

    title = models.CharField(max_length=200)
    organization = models.CharField(max_length=200, blank=True)
    kind = models.CharField(
        max_length=20,
        choices=Kind.choices,
        default=Kind.OTHER,
    )
    date = models.DateField(blank=True, null=True)
    highlight = models.CharField(
        max_length=200,
        blank=True,
        help_text='Angka/hasil singkat, mis: "Top 1%", "Gold Medal", "Winner".',
    )
    description = models.TextField(blank=True)
    link = models.URLField(blank=True)
    is_featured = models.BooleanField(
        default=False,
        db_index=True,
        help_text='Tampilkan sebagai highlight di halaman utama.',
    )
    ordering = models.PositiveIntegerField(default=0)

    class Meta:
        ordering = ['ordering', '-date', 'title']

    def __str__(self):
        return self.title


class Certificate(models.Model):
    name = models.CharField(max_length=200)
    issuer = models.CharField(max_length=200)
    issue_date = models.DateField(blank=True, null=True)
    credential_id = models.CharField(max_length=200, blank=True)
    credential_url = models.URLField(blank=True)
    file = models.FileField(
        upload_to='certificates/files/',
        blank=True,
        null=True,
        help_text='Upload sertifikat (PDF/JPG/PNG).',
        validators=[FileExtensionValidator(SAFE_CERTIFICATE_EXTENSIONS), validate_document_file_size],
    )
    image = models.ImageField(upload_to='certificates/', blank=True, null=True, help_text='Legacy field. Gunakan "file" untuk upload baru.')
    ordering = models.PositiveIntegerField(default=0)
    is_featured = models.BooleanField(
        default=False,
        db_index=True,
        help_text='Tampilkan di highlight sertifikat.',
    )

    class Meta:
        ordering = ['ordering', '-issue_date', 'name']

    def __str__(self):
        return f'{self.name} - {self.issuer}'

    @property
    def is_pdf(self):
        if self.file:
            return self.file.name.lower().endswith('.pdf')
        return False


class Education(models.Model):
    institution = models.CharField(max_length=200)
    degree = models.CharField(max_length=200, help_text='Contoh: Sarjana Komputer, S1 Teknik Informatika')
    start_date = models.DateField()
    end_date = models.DateField(blank=True, null=True, help_text='Kosongkan jika masih berlangsung.')
    description = models.TextField(blank=True)
    ordering = models.PositiveIntegerField(default=0)

    class Meta:
        ordering = ['ordering', '-start_date']
        verbose_name_plural = 'Education'

    def __str__(self):
        return f'{self.institution} - {self.degree}'


class Experience(models.Model):
    class EmploymentType(models.TextChoices):
        RESEARCH = 'Research & Academic', 'Research & Academic'
        INTERNSHIP = 'Industrial Internship', 'Industrial Internship'
        APPRENTICESHIP = 'Apprenticeship', 'Apprenticeship / Virtual Intern'
        ORGANIZATION = 'Organizational Leadership', 'Organizational Leadership'
        PROGRAM = 'Talent Acceleration', 'Talent Acceleration'
        BOOTCAMP = 'Bootcamp & Training', 'Bootcamp & Training'
        OTHER = 'Other', 'Other'

    class LocationType(models.TextChoices):
        ON_SITE = 'On-site', 'On-site'
        REMOTE = 'Remote', 'Remote'
        HYBRID = 'Hybrid', 'Hybrid'

    title = models.CharField(max_length=200, help_text='Contoh: Research Assistant, Data Center Intern')
    organization = models.CharField(max_length=200, help_text='Contoh: LPPM UPI YPTK Padang, Dinas Komunikasi dan Informatika')
    employment_type = models.CharField(
        max_length=50,
        choices=EmploymentType.choices,
        default=EmploymentType.INTERNSHIP,
    )
    location = models.CharField(max_length=150, blank=True, help_text='Contoh: Padang, Sumatera Barat')
    location_type = models.CharField(
        max_length=30,
        choices=LocationType.choices,
        default=LocationType.ON_SITE,
    )
    start_date = models.DateField()
    end_date = models.DateField(blank=True, null=True, help_text='Kosongkan jika masih aktif / berlangsung.')
    is_current = models.BooleanField(default=False, help_text='Centang jika ini adalah posisi aktif Anda saat ini.')
    description = models.TextField(help_text='Deskripsi ruang lingkup pekerjaan dan tanggung jawab.')
    highlights = models.TextField(
        blank=True,
        help_text='Poin-poin pencapaian atau metrik terukur. Pisahkan setiap poin dengan baris baru.',
    )
    skills = models.ManyToManyField(Skill, blank=True, related_name='experiences')
    technologies_summary = models.CharField(
        max_length=255,
        blank=True,
        help_text='Ringkasan tech stack (misal: "Python, Docker, Kafka, YOLOv8")',
    )
    link = models.URLField(blank=True, help_text='Tautan proyek, dokumen pendukung, atau sertifikat terkait.')
    is_featured = models.BooleanField(default=True, db_index=True, help_text='Tampilkan di sorotan utama portfolio.')
    ordering = models.PositiveIntegerField(default=0, db_index=True)

    class Meta:
        ordering = ['ordering', '-start_date', 'title']
        verbose_name = 'Experience'
        verbose_name_plural = 'Experiences'

    def __str__(self):
        return f'{self.title} - {self.organization}'

    @property
    def highlights_list(self):
        if not self.highlights:
            return []
        lines = [line.strip().lstrip('-•* ') for line in self.highlights.split('\n')]
        return [line for line in lines if line]

    @property
    def formatted_technologies(self):
        if self.technologies_summary:
            return [t.strip() for t in self.technologies_summary.split(',') if t.strip()]
        return [s.name for s in self.skills.all()]


class Publication(models.Model):
    title = models.CharField(max_length=300)
    slug = models.SlugField(max_length=320, unique=True, blank=True)
    authors = models.CharField(max_length=300, help_text='Daftar penulis dipisah koma.')
    journal = models.CharField(max_length=200)
    volume_issue = models.CharField(max_length=100, blank=True)
    pages = models.CharField(max_length=50, blank=True)
    published_date = models.DateField(db_index=True)
    doi = models.CharField(max_length=120, blank=True, null=True, unique=True)
    url = models.URLField(blank=True)
    abstract = models.TextField(blank=True)
    index_badge = models.CharField(
        max_length=80,
        blank=True,
        help_text='Contoh: SINTA 3, IEEE, Scopus',
    )
    is_featured = models.BooleanField(default=True, db_index=True)
    ordering = models.PositiveIntegerField(default=0, db_index=True)

    class Meta:
        ordering = ['ordering', '-published_date', 'title']

    def save(self, *args, **kwargs):
        if not self.slug:
            self.slug = _generate_unique_slug(Publication, self.title, self.pk, max_length=320)
        super().save(*args, **kwargs)

    def __str__(self):
        return f'{self.title} ({self.journal})'


