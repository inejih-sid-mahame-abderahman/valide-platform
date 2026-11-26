# core/models.py
from django.db import models
from django.contrib.auth.models import AbstractUser
from django.core.validators import MinValueValidator, MaxValueValidator
from django.utils.text import slugify
from decimal import Decimal


# =========================================================
# 1. USER
# =========================================================

class User(AbstractUser):
    """Custom User model with role and phone number."""

    ROLE_CHOICES = (
        ('admin', 'Admin'),
        ('student', 'Student'),
    )

    role = models.CharField(
        max_length=20,
        choices=ROLE_CHOICES,
        default='student',   # ✅ FIX: كان ناقصًا
    )

    phone_number = models.CharField(
        max_length=20,
        unique=True,
        help_text="Primary contact number for the user"
    )

    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    # Fix reverse accessor clashes with Django's auth
    groups = models.ManyToManyField(
        'auth.Group',
        related_name='core_user_set',
        blank=True,
        help_text='The groups this user belongs to.',
        verbose_name='groups',
    )
    user_permissions = models.ManyToManyField(
        'auth.Permission',
        related_name='core_user_set',
        blank=True,
        help_text='Specific permissions for this user.',
        verbose_name='user permissions',
    )

    @property
    def full_name(self):
        return f"{self.first_name} {self.last_name}".strip() or self.username

    def __str__(self):
        return self.username


# =========================================================
# 2. PRODUCTS
# =========================================================

class Category(models.Model):
    """Product categories like Saudi Scholarships, PhD, etc."""

    name = models.CharField(max_length=100, unique=True)
    slug = models.SlugField(max_length=100, unique=True, blank=True)
    description = models.TextField(blank=True)
    icon_class = models.CharField(
        max_length=50,
        blank=True,
        help_text="Font Awesome or custom icon class"
    )

    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        verbose_name_plural = "Categories"
        ordering = ['name']

    def save(self, *args, **kwargs):
        if not self.slug:
            self.slug = slugify(self.name, allow_unicode=True)
        super().save(*args, **kwargs)

    def __str__(self):
        return self.name


class DigitalProduct(models.Model):
    """Digital products like guides, templates, etc."""

    # Basic Information
    name = models.CharField(max_length=200)
    slug = models.SlugField(max_length=200, unique=True, blank=True)
    category = models.ForeignKey(
        Category,
        on_delete=models.CASCADE,
        related_name='products'
    )

    # Pricing
    price = models.DecimalField(
        max_digits=10,
        decimal_places=2,
        validators=[MinValueValidator(Decimal('0.00'))]
    )
    old_price = models.DecimalField(
        max_digits=10,
        decimal_places=2,
        blank=True,
        null=True,
        validators=[MinValueValidator(Decimal('0.00'))],
        help_text="Original price for discount display"
    )

    # Description and Details
    description = models.TextField()
    features = models.JSONField(
        default=list,
        help_text="List of product features/benefits"
    )

    # Product specifications
    pages = models.PositiveIntegerField(
        blank=True, null=True,
        help_text="Number of pages in guide"
    )
    language = models.CharField(max_length=50, blank=True, default="English, Arabic")
    format_info = models.CharField(max_length=100, blank=True, default="PDF + editable DOCX")
    included_files = models.PositiveIntegerField(
        blank=True, null=True,
        help_text="Number of files included"
    )

    # Images and Media (stored as URLs)
    image_1_url = models.URLField(max_length=500, blank=True)
    image_2_url = models.URLField(max_length=500, blank=True)
    image_3_url = models.URLField(max_length=500, blank=True)
    image_4_url = models.URLField(max_length=500, blank=True)
    image_5_url = models.URLField(max_length=500, blank=True)
    intro_video_url = models.URLField(
        max_length=500, blank=True,
        help_text="YouTube or Vimeo URL"
    )

    # Gradient colors for UI display
    gradient_start = models.CharField(max_length=20, default="#F97316")
    gradient_end = models.CharField(max_length=20, default="#FB923C")

    # Statistics
    downloads = models.PositiveIntegerField(default=0)
    popularity_score = models.PositiveIntegerField(
        default=0, help_text="0-100 popularity score"
    )
    views = models.PositiveIntegerField(default=0)

    # Flags
    is_active = models.BooleanField(default=True)
    is_featured = models.BooleanField(default=False)
    is_bestseller = models.BooleanField(default=False)

    # Timestamps
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        ordering = ['-created_at']
        indexes = [
            models.Index(fields=['slug']),
            models.Index(fields=['category', 'is_active']),
            models.Index(fields=['price']),
        ]

    def save(self, *args, **kwargs):
        if not self.slug:
            self.slug = slugify(self.name, allow_unicode=True)
        super().save(*args, **kwargs)

    @property
    def average_rating(self):
        """Calculate average rating from reviews."""
        reviews = self.reviews.all()
        if reviews.exists():
            return round(sum(r.rating for r in reviews) / reviews.count(), 1)
        return 0.0

    @property
    def review_count(self):
        return self.reviews.count()

    @property
    def get_all_images(self):
        """Return list of all image URLs that are not empty."""
        urls = [
            self.image_1_url,
            self.image_2_url,
            self.image_3_url,
            self.image_4_url,
            self.image_5_url,
        ]
        return [url for url in urls if url]

    def __str__(self):
        return self.name


# =========================================================
# 3. REVIEWS
# =========================================================

class Review(models.Model):
    """User reviews for products."""

    product = models.ForeignKey(
        DigitalProduct,
        on_delete=models.CASCADE,
        related_name='reviews'
    )

    user_name = models.CharField(max_length=100)
    user_country = models.CharField(max_length=100, blank=True)
    user_initials = models.CharField(
        max_length=10, blank=True,
        help_text="First two letters of name"
    )

    rating = models.PositiveIntegerField(
        validators=[MinValueValidator(1), MaxValueValidator(5)]
    )
    comment = models.TextField()

    is_approved = models.BooleanField(default=True)
    is_featured = models.BooleanField(default=False)

    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        ordering = ['-created_at']
        indexes = [
            models.Index(fields=['product', 'rating']),
            models.Index(fields=['is_approved', 'created_at']),
        ]

    def save(self, *args, **kwargs):
        if not self.user_initials and self.user_name:
            # Take first two characters, handle Unicode
            chars = [c for c in self.user_name.strip() if c.isalpha()]
            self.user_initials = ''.join(chars[:2]).upper()
        super().save(*args, **kwargs)

    def __str__(self):
        return f"{self.user_name} - {self.product.name} ({self.rating}★)"


# =========================================================
# 4. PAYMENTS
# =========================================================

class PaymentMethod(models.Model):
    """Available payment methods."""

    METHOD_TYPES = (
        ('mauritania', 'Mauritania'),
        ('international', 'International'),
    )

    name = models.CharField(max_length=50, unique=True)
    slug = models.SlugField(max_length=50, unique=True, blank=True)
    method_type = models.CharField(
        max_length=20,
        choices=METHOD_TYPES,
        default='mauritania'
    )
    is_active = models.BooleanField(default=True)
    icon_class = models.CharField(max_length=50, blank=True)

    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        ordering = ['method_type', 'name']

    def save(self, *args, **kwargs):
        if not self.slug:
            self.slug = slugify(self.name, allow_unicode=True)
        super().save(*args, **kwargs)

    def __str__(self):
        return f"{self.name} ({self.get_method_type_display()})"


class Payment(models.Model):
    """Payment records for orders."""

    PAYMENT_STATUS = (
        ('pending', 'Pending'),
        ('confirmed', 'Confirmed'),
        ('completed', 'Completed'),
        ('failed', 'Failed'),
        ('refunded', 'Refunded'),
    )

    product = models.ForeignKey(
        DigitalProduct,
        on_delete=models.CASCADE,
        related_name='payments'
    )

    # User who made the payment
    user = models.ForeignKey(
        User,
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name='payments'
    )

    # Customer information (denormalized for order history)
    customer_name = models.CharField(max_length=200)
    customer_phone = models.CharField(max_length=20)
    customer_country = models.CharField(max_length=100, blank=True)

    # Payment details
    method = models.ForeignKey(
        PaymentMethod,
        on_delete=models.SET_NULL,
        null=True,
        related_name='payments'
    )
    method_type = models.CharField(
        max_length=20,
        choices=PaymentMethod.METHOD_TYPES,
        default='mauritania'
    )

    amount = models.DecimalField(
        max_digits=10,
        decimal_places=2,
        validators=[MinValueValidator(Decimal('0.01'))]
    )

    # Screenshot (stored as URL)
    screenshot_url = models.URLField(
        max_length=500, blank=True,
        help_text="Cloudinary URL of payment proof"
    )

    # Payment details (manual entry by admin)
    payment_reference = models.CharField(
        max_length=100, blank=True,
        help_text="Reference number provided by customer"
    )
    admin_notes = models.TextField(
        blank=True,
        help_text="Internal notes for admin"
    )

    # Status
    status = models.CharField(
        max_length=20, choices=PAYMENT_STATUS, default='pending'
    )

    # Timestamps
    order_date = models.DateTimeField(auto_now_add=True)
    confirmation_date = models.DateTimeField(null=True, blank=True)
    completion_date = models.DateTimeField(null=True, blank=True)

    class Meta:
        ordering = ['-order_date']
        indexes = [
            models.Index(fields=['status']),
            models.Index(fields=['method_type']),
            models.Index(fields=['order_date']),
        ]

    def __str__(self):
        return f"Payment #{self.id} - {self.customer_name} - {self.product.name}"


# =========================================================
# 5. WHATSAPP CONVERSATIONS
# =========================================================

class WhatsAppConversation(models.Model):
    """Track WhatsApp conversations with customers."""

    CONVERSATION_STATUS = (
        ('new', 'New'),
        ('pending_payment', 'Pending Payment'),
        ('payment_sent', 'Payment Sent'),
        ('completed', 'Completed'),
    )

    payment = models.OneToOneField(
        Payment,
        on_delete=models.CASCADE,
        related_name='whatsapp_conversation'
    )

    customer_phone = models.CharField(max_length=20)
    customer_name = models.CharField(max_length=200, blank=True)

    last_message = models.TextField(blank=True)
    last_message_date = models.DateTimeField(auto_now=True)

    status = models.CharField(
        max_length=20, choices=CONVERSATION_STATUS, default='new'
    )

    # Manual admin notes
    notes = models.TextField(blank=True)

    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ['-created_at']

    def __str__(self):
        return f"Conversation #{self.id} - {self.customer_name or self.customer_phone}"


# =========================================================
# 6. SITE SETTINGS
# =========================================================

class SiteSettings(models.Model):
    """Global site settings that can be managed from admin."""

    site_name = models.CharField(max_length=100, default="MouriScholar")
    site_tagline = models.CharField(
        max_length=200,
        default="Your Gateway to Scholarships and Studying Abroad"
    )

    # Contact information
    whatsapp_number = models.CharField(max_length=20, default="22231708835")
    whatsapp_link = models.URLField(max_length=200, blank=True)
    email = models.EmailField(max_length=200, blank=True)

    # Social media
    instagram_url = models.URLField(max_length=200, blank=True)
    facebook_url = models.URLField(max_length=200, blank=True)
    youtube_url = models.URLField(max_length=200, blank=True)

    # Default pricing
    default_currency = models.CharField(max_length=10, default="USD")
    default_price = models.DecimalField(
        max_digits=10, decimal_places=2, default=19.00
    )

    # SEO & Meta
    meta_title = models.CharField(max_length=200, blank=True)
    meta_description = models.TextField(blank=True)

    # Value proposition
    value_proposition = models.TextField(blank=True)

    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        verbose_name_plural = "Site Settings"

    def __str__(self):
        return self.site_name


# =========================================================
# 7. FAQ
# =========================================================

class FAQ(models.Model):
    """Frequently Asked Questions."""

    question = models.CharField(max_length=500)
    answer = models.TextField()
    category = models.CharField(max_length=50, default='general')

    # Language support for translation
    language = models.CharField(max_length=10, default='en')

    display_order = models.PositiveIntegerField(default=0)
    is_active = models.BooleanField(default=True)

    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        ordering = ['display_order']
        indexes = [
            models.Index(fields=['category', 'is_active']),
            models.Index(fields=['language']),
        ]

    def __str__(self):
        return self.question[:100]


# =========================================================
# 8. PRODUCT STATISTICS (Analytics)
# =========================================================

class ProductStatistics(models.Model):
    """Daily statistics for products for analytics."""

    product = models.ForeignKey(
        DigitalProduct,
        on_delete=models.CASCADE,
        related_name='statistics'
    )

    date = models.DateField(auto_now_add=True)

    views_today = models.PositiveIntegerField(default=0)
    downloads_today = models.PositiveIntegerField(default=0)
    orders_today = models.PositiveIntegerField(default=0)

    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        unique_together = ['product', 'date']
        ordering = ['-date']
        verbose_name_plural = "Product Statistics"

    def __str__(self):
        return f"{self.product.name} - {self.date}"


# =========================================================
# 15. COURSES — Course, Module, Lesson
# =========================================================

class Course(models.Model):
    """دورة تعليمية (Masterclass) تحتوي على وحدات ودروس."""

    title = models.CharField(max_length=200)
    slug = models.SlugField(max_length=200, unique=True, blank=True)

    # الوصف
    short_description = models.TextField(
        blank=True, help_text="وصف مختصر للبطاقة"
    )
    full_description = models.TextField(
        blank=True, help_text="الوصف الكامل للصفحة التفصيلية"
    )

    # الوسائط (روابط Cloudinary/YouTube)
    thumbnail_url = models.URLField(
        max_length=500, blank=True,
        help_text="صورة الغلاف (Cloudinary URL)"
    )
    intro_video_url = models.URLField(
        max_length=500, blank=True,
        help_text="فيديو تعريفي (YouTube / Vimeo / Cloudinary)"
    )

    # السعر
    price = models.DecimalField(
        max_digits=10, decimal_places=2,
        validators=[MinValueValidator(Decimal('0.00'))]
    )
    old_price = models.DecimalField(
        max_digits=10, decimal_places=2,
        blank=True, null=True,
        validators=[MinValueValidator(Decimal('0.00'))],
        help_text="السعر قبل الخصم (للعرض فقط)"
    )

    # الحالة
    is_open = models.BooleanField(
        default=False,
        help_text="هل التسجيل مفتوح؟ (يفتح/يُغلق من الأدمن)"
    )
    is_active = models.BooleanField(
        default=True,
        help_text="هل الكورس ظاهر في الموقع؟"
    )

    # إحصائيات
    total_students = models.PositiveIntegerField(default=0)

    # Timestamps
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        ordering = ['-created_at']
        verbose_name = "Course"
        verbose_name_plural = "Courses"
        indexes = [
            models.Index(fields=['slug']),
            models.Index(fields=['is_open', 'is_active']),
        ]

    def save(self, *args, **kwargs):
        if not self.slug:
            self.slug = slugify(self.title, allow_unicode=True)
        super().save(*args, **kwargs)

    @property
    def total_lessons(self):
        return Lesson.objects.filter(module__course=self).count()

    @property
    def total_modules(self):
        return self.modules.count()

    def __str__(self):
        return self.title


class Module(models.Model):
    """وحدة داخل الكورس — تحتوي على عدة دروس."""

    course = models.ForeignKey(
        Course, on_delete=models.CASCADE, related_name='modules'
    )
    title = models.CharField(max_length=200)
    description = models.TextField(blank=True)
    order = models.PositiveIntegerField(default=0, help_text="ترتيب العرض")

    is_open = models.BooleanField(
        default=True,
        help_text="هل يمكن للطالب فتح هذه الوحدة؟"
    )
    is_published = models.BooleanField(
        default=False,
        help_text="هل الوحدة منشورة داخل الكورس؟"
    )

    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ['order', 'id']
        verbose_name = "Module"
        verbose_name_plural = "Modules"
        indexes = [
            models.Index(fields=['course', 'order']),
        ]

    @property
    def total_lessons(self):
        return self.lessons.count()

    def __str__(self):
        return f"{self.course.title} → {self.title}"


class Lesson(models.Model):
    """درس داخل وحدة — فيديو + نص + مرفقات."""

    module = models.ForeignKey(
        Module, on_delete=models.CASCADE, related_name='lessons'
    )
    title = models.CharField(max_length=200)
    description = models.TextField(blank=True)
    order = models.PositiveIntegerField(default=0)

    # 🔑 المحتوى
    video_url = models.URLField(
        max_length=500, blank=True,
        help_text="رابط الفيديو (YouTube / Vimeo / Cloudinary)"
    )
    content_html = models.TextField(
        blank=True,
        help_text="نص/HTML للملاحظات والشرح"
    )
    attachment_urls = models.JSONField(
        default=list, blank=True,
        help_text="قائمة روابط PDF/DOCX من Cloudinary"
    )

    # المدة (للعرض فقط)
    duration_minutes = models.PositiveIntegerField(default=0)

    # 🔑 الفتح والإغلاق
    is_open = models.BooleanField(
        default=False,
        help_text="هل الدرس مفتوح للطلاب؟"
    )
    is_preview = models.BooleanField(
        default=False,
        help_text="هل هذا درس معاينة مجانية بدون شراء؟"
    )

    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ['order', 'id']
        verbose_name = "Lesson"
        verbose_name_plural = "Lessons"
        indexes = [
            models.Index(fields=['module', 'order']),
            models.Index(fields=['is_open', 'is_preview']),
        ]

    @property
    def has_quiz(self):
        """هل يوجد اختبار مرتبط بهذا الدرس؟"""
        return hasattr(self, 'quiz')

    def __str__(self):
        return f"{self.module.title} → {self.title}"


# =========================================================
# 16. COURSE ACCESS — من عنده وصول للكورس
# =========================================================

class CourseAccess(models.Model):
    """يمنح الطالب وصولاً لكورس معين."""

    user = models.ForeignKey(
        User, on_delete=models.CASCADE, related_name='course_access'
    )
    course = models.ForeignKey(
        Course, on_delete=models.CASCADE, related_name='user_access'
    )
    granted_by = models.ForeignKey(
        User, on_delete=models.SET_NULL, null=True, blank=True,
        related_name='granted_course_access'
    )
    is_active = models.BooleanField(default=True)
    granted_at = models.DateTimeField(auto_now_add=True)
    expires_at = models.DateTimeField(null=True, blank=True)

    class Meta:
        verbose_name = "Course Access"
        verbose_name_plural = "Course Accesses"
        constraints = [
            models.UniqueConstraint(
                fields=['user', 'course'],
                name='unique_user_course_access'
            )
        ]
        indexes = [
            models.Index(fields=['user', 'course', 'is_active']),
        ]

    def __str__(self):
        return f"{self.user.username} → {self.course.title}"


# =========================================================
# 17. COURSE PAYMENT — جدول دفع منفصل للكورسات
# =========================================================

class CoursePayment(models.Model):
    """سجل دفع لكورس — منفصل عن Payment الخاص بالمنتجات."""

    course = models.ForeignKey(
        Course, on_delete=models.CASCADE, related_name='payments'
    )
    user = models.ForeignKey(
        User, on_delete=models.SET_NULL, null=True, blank=True,
        related_name='course_payments'
    )

    # معلومات العميل (denormalized — نفس نمط Payment)
    customer_name = models.CharField(max_length=200)
    customer_phone = models.CharField(max_length=20)
    customer_country = models.CharField(max_length=100, blank=True)

    # طريقة الدفع
    method = models.ForeignKey(
        PaymentMethod, on_delete=models.SET_NULL, null=True,
        related_name='course_payments'
    )
    method_type = models.CharField(
        max_length=20,
        choices=PaymentMethod.METHOD_TYPES,
        default='mauritania'
    )

    # المبلغ
    amount = models.DecimalField(
        max_digits=10, decimal_places=2,
        validators=[MinValueValidator(Decimal('0.01'))]
    )

    # إثبات الدفع
    screenshot_url = models.URLField(
        max_length=500, blank=True,
        help_text="Cloudinary URL لإيصال الدفع"
    )
    payment_reference = models.CharField(max_length=100, blank=True)
    admin_notes = models.TextField(blank=True)

    # الحالة
    status = models.CharField(
        max_length=20,
        choices=Payment.PAYMENT_STATUS,
        default='pending'
    )

    # Timestamps
    order_date = models.DateTimeField(auto_now_add=True)
    confirmation_date = models.DateTimeField(null=True, blank=True)

    class Meta:
        ordering = ['-order_date']
        verbose_name = "Course Payment"
        verbose_name_plural = "Course Payments"
        indexes = [
            models.Index(fields=['status']),
            models.Index(fields=['order_date']),
            models.Index(fields=['customer_phone']),
        ]

    def __str__(self):
        return f"CoursePayment #{self.id} - {self.customer_name} - {self.course.title}"


# =========================================================
# 18. LESSON PROGRESS — تتبع تقدم الطالب
# =========================================================

class LessonProgress(models.Model):
    """تتبع إكمال الطالب لكل درس + حالة الاختبار."""

    user = models.ForeignKey(
        User, on_delete=models.CASCADE, related_name='lesson_progress'
    )
    lesson = models.ForeignKey(
        Lesson, on_delete=models.CASCADE, related_name='progress_records'
    )

    # حالة الدرس
    is_completed = models.BooleanField(default=False)
    completed_at = models.DateTimeField(null=True, blank=True)
    last_viewed_at = models.DateTimeField(auto_now=True)

    # ✅ حالة الاختبار (جديد)
    quiz_passed = models.BooleanField(
        default=False,
        help_text="هل اجتاز اختبار الدرس؟"
    )
    quiz_passed_at = models.DateTimeField(null=True, blank=True)
    quiz_attempts_count = models.PositiveIntegerField(
        default=0,
        help_text="عدد محاولات الاختبار"
    )
    quiz_best_score = models.PositiveIntegerField(
        default=0,
        help_text="أفضل نسبة نجاح (%)"
    )

    class Meta:
        verbose_name = "Lesson Progress"
        verbose_name_plural = "Lesson Progress"
        constraints = [
            models.UniqueConstraint(
                fields=['user', 'lesson'],
                name='unique_user_lesson_progress'
            )
        ]
        indexes = [
            models.Index(fields=['user', 'lesson']),
            models.Index(fields=['quiz_passed']),
        ]

    def __str__(self):
        status = "✓" if self.is_completed else "…"
        return f"{status} {self.user.username} → {self.lesson.title}"


# =========================================================
# 19. LESSON QUIZ — الاختبار القصير لكل درس
# =========================================================

class LessonQuiz(models.Model):
    """اختبار قصير مرتبط بدرس — الطالب لازم ينجح فيه عشان يفتح الدرس التالي."""

    lesson = models.OneToOneField(
        Lesson, on_delete=models.CASCADE, related_name='quiz'
    )

    title = models.CharField(
        max_length=200,
        default="اختبار الدرس",
        help_text="عنوان الاختبار (افتراضي: اختبار الدرس)"
    )
    description = models.TextField(
        blank=True,
        help_text="تعليمات الاختبار (اختياري)"
    )

    # نسبة النجاح المطلوبة
    pass_percentage = models.PositiveIntegerField(
        default=70,
        validators=[MinValueValidator(50), MaxValueValidator(100)],
        help_text="نسبة النجاح المطلوبة (افتراضي: 70%)"
    )

    # إعدادات
    is_active = models.BooleanField(
        default=True,
        help_text="هل الاختبار مفعّل؟"
    )
    max_attempts = models.PositiveIntegerField(
        default=0,
        help_text="الحد الأقصى للمحاولات (0 = غير محدود)"
    )

    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        verbose_name = "Lesson Quiz"
        verbose_name_plural = "Lesson Quizzes"

    def __str__(self):
        return f"Quiz: {self.lesson.title}"

    @property
    def total_questions(self):
        return self.questions.count()


# =========================================================
# 20. QUIZ QUESTION — أسئلة الاختبار
# =========================================================

class QuizQuestion(models.Model):
    """سؤال داخل اختبار الدرس — اختر من متعدد."""

    quiz = models.ForeignKey(
        LessonQuiz, on_delete=models.CASCADE, related_name='questions'
    )

    question_text = models.TextField(
        help_text="نص السؤال"
    )

    # الاختيارات (A, B, C, D)
    option_a = models.CharField(max_length=500)
    option_b = models.CharField(max_length=500)
    option_c = models.CharField(max_length=500, blank=True)
    option_d = models.CharField(max_length=500, blank=True)

    CORRECT_CHOICES = (
        ('a', 'A'),
        ('b', 'B'),
        ('c', 'C'),
        ('d', 'D'),
    )
    correct_option = models.CharField(
        max_length=1,
        choices=CORRECT_CHOICES,
        help_text="الاختيار الصحيح"
    )

    # شرح الإجابة (اختياري)
    explanation = models.TextField(
        blank=True,
        help_text="شرح الإجابة الصحيحة (يظهر بعد الإجابة)"
    )

    order = models.PositiveIntegerField(default=0)

    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ['order', 'id']
        verbose_name = "Quiz Question"
        verbose_name_plural = "Quiz Questions"
        indexes = [
            models.Index(fields=['quiz', 'order']),
        ]

    def __str__(self):
        return f"Q{self.order}: {self.question_text[:60]}"

    @property
    def correct_option_text(self):
        """إرجاع نص الاختيار الصحيح — مفيد للعرض."""
        return {
            'a': self.option_a,
            'b': self.option_b,
            'c': self.option_c,
            'd': self.option_d,
        }.get(self.correct_option, '')


# =========================================================
# 21. QUIZ ATTEMPT — محاولة الطالب في اختبار الدرس
# =========================================================

class QuizAttempt(models.Model):
    """سجل محاولة الطالب في اختبار الدرس."""

    user = models.ForeignKey(
        User, on_delete=models.CASCADE, related_name='quiz_attempts'
    )
    quiz = models.ForeignKey(
        LessonQuiz, on_delete=models.CASCADE, related_name='attempts'
    )

    # النتيجة
    total_questions = models.PositiveIntegerField(default=0)
    correct_answers = models.PositiveIntegerField(default=0)
    score_percentage = models.PositiveIntegerField(
        default=0,
        help_text="النسبة المئوية للنجاح"
    )
    passed = models.BooleanField(
        default=False,
        help_text="هل نجح في الاختبار؟"
    )

    # Timestamps
    started_at = models.DateTimeField(auto_now_add=True)
    completed_at = models.DateTimeField(null=True, blank=True)

    # المدة بالثواني
    time_spent_seconds = models.PositiveIntegerField(default=0)

    class Meta:
        ordering = ['-started_at']
        verbose_name = "Quiz Attempt"
        verbose_name_plural = "Quiz Attempts"
        indexes = [
            models.Index(fields=['user', 'quiz']),
            models.Index(fields=['passed']),
        ]

    def __str__(self):
        status = "✓ نجح" if self.passed else "✗ فشل"
        return f"{status} - {self.user.username} - {self.quiz.lesson.title} - {self.score_percentage}%"


# =========================================================
# 22. QUIZ ANSWER — إجابة الطالب على سؤال محدد
# =========================================================

class QuizAnswer(models.Model):
    """إجابة الطالب على سؤال داخل محاولة معينة."""

    attempt = models.ForeignKey(
        QuizAttempt, on_delete=models.CASCADE, related_name='answers'
    )
    question = models.ForeignKey(
        QuizQuestion, on_delete=models.CASCADE, related_name='student_answers'
    )

    selected_option = models.CharField(
        max_length=1,
        choices=QuizQuestion.CORRECT_CHOICES,
        blank=True,
        help_text="الاختيار الذي اختاره الطالب"
    )
    is_correct = models.BooleanField(
        default=False,
        help_text="هل الإجابة صحيحة؟"
    )

    answered_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        verbose_name = "Quiz Answer"
        verbose_name_plural = "Quiz Answers"
        constraints = [
            models.UniqueConstraint(
                fields=['attempt', 'question'],
                name='unique_attempt_question_answer'
            )
        ]

    def __str__(self):
        status = "✓" if self.is_correct else "✗"
        return f"{status} {self.question.question_text[:40]}"