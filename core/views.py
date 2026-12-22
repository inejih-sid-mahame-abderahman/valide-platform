# core/views.py
from django.shortcuts import render, get_object_or_404, redirect
from django.contrib.auth import authenticate, login, logout
from django.contrib.auth.decorators import login_required
from django.views.decorators.http import require_http_methods
from django.core.serializers.json import DjangoJSONEncoder
from django.db.models import Avg, Count, Q, Sum
from decimal import Decimal
import json

from .models import (
    DigitalProduct,
    Category,
    Payment,
    PaymentMethod,
    Review,
    SiteSettings,
    FAQ,
)
# =========================================================
# PUBLIC VIEWS 
# =========================================================

def course(request):
   
    return render(request, 'features/course.html')

def suidischolershipmasterclasscourse(request):
   
    return render(request, 'features/suidscholershipmasterclasscourse.html')
def english(request):
   
    return render(request, 'features/studentcourse.html')

def scholerships(request):
    return render(request, 'features/scholerships.html')
def home(request):
    """Homepage: featured products, reviews, site settings, FAQs — all from DB."""

    # Featured products (falls back to latest 6 if none flagged)
    featured_products = DigitalProduct.objects.filter(
        is_active=True, is_featured=True
    ).order_by('-popularity_score', '-created_at')[:6]

    if not featured_products:
        featured_products = DigitalProduct.objects.filter(
            is_active=True
        ).order_by('-created_at')[:6]

    # Featured reviews (approved + featured first, then latest)
    featured_reviews = Review.objects.filter(
        is_approved=True, is_featured=True
    ).select_related('product')[:10]

    if not featured_reviews:
        featured_reviews = Review.objects.filter(
            is_approved=True
        ).select_related('product')[:10]

    # Site settings (singleton)
    site_settings = SiteSettings.objects.first()

    # FAQs
    faqs = FAQ.objects.filter(is_active=True).order_by('display_order')

    # All categories (for nav/filters if needed)
    categories = Category.objects.all()

    # Aggregate stats from DB
    total_products = DigitalProduct.objects.filter(is_active=True).count()
    total_reviews = Review.objects.filter(is_approved=True).count()

    return render(request, 'features/home.html', {
        'featured_products': featured_products,
        'featured_reviews': featured_reviews,
        'site_settings': site_settings,
        'faqs': faqs,
        'categories': categories,
        'total_products': total_products,
        'total_reviews': total_reviews,
    })


def products(request):
    """Products listing page — all products from DB."""
    from django.core.serializers.json import DjangoJSONEncoder
    import json

    all_products = DigitalProduct.objects.filter(
        is_active=True
    ).select_related('category').order_by('-created_at')

    categories = Category.objects.all()

    # Serialize products for JS
    products_json = json.dumps([
        {
            'id': p.id,
            'slug': p.slug,
            'name': p.name,
            'description': p.description,
            'price': float(p.price),
            'old_price': float(p.old_price) if p.old_price else None,
            'image_1_url': p.image_1_url or '',
            'image_2_url': p.image_2_url or '',
            'image_3_url': p.image_3_url or '',
            'image_4_url': p.image_4_url or '',
            'image_5_url': p.image_5_url or '',
            'gradient_start': p.gradient_start,
            'gradient_end': p.gradient_end,
            'category_id': p.category.id,
            'category_name': p.category.name,
            'category_slug': p.category.slug,
            'rating': float(p.average_rating),
            'review_count': p.review_count,
            'downloads': p.downloads,
            'popularity_score': p.popularity_score,
            'is_featured': p.is_featured,
            'is_bestseller': p.is_bestseller,
            'created_at': p.created_at.isoformat(),
        }
        for p in all_products
    ], cls=DjangoJSONEncoder)

    # Serialize categories for JS
    categories_json = json.dumps([
        {
            'id': c.id,
            'name': c.name,
            'slug': c.slug,
            'count': c.products.filter(is_active=True).count(),
        }
        for c in categories
    ], cls=DjangoJSONEncoder)

    return render(request, 'features/products.html', {
        'all_products': all_products,
        'categories': categories,
        'products_json': products_json,
        'categories_json': categories_json,
    })
@login_required(login_url='core:admin_login')
def admin_reviews(request):
    """Manage all product reviews — approve, feature, delete."""
    from django.contrib import messages

    # Handle actions
    if request.method == 'POST':
        action = request.POST.get('action', '')
        review_id = request.POST.get('review_id')

        try:
            review = Review.objects.get(pk=review_id)
        except Review.DoesNotExist:
            messages.error(request, 'Review not found.')
            return redirect('core:admin_reviews')

        if action == 'approve':
            review.is_approved = True
            review.save()
            messages.success(request, f'Review by {review.user_name} approved.')

        elif action == 'unapprove':
            review.is_approved = False
            review.save()
            messages.success(request, f'Review by {review.user_name} hidden from public.')

        elif action == 'feature':
            review.is_featured = True
            review.save()
            messages.success(request, f'Review by {review.user_name} marked as featured.')

        elif action == 'unfeature':
            review.is_featured = False
            review.save()
            messages.success(request, f'Review by {review.user_name} removed from featured.')

        elif action == 'delete':
            name = review.user_name
            review.delete()
            messages.success(request, f'Review by {name} deleted.')

        return redirect('core:admin_reviews')

    # Read + filters
    qs = Review.objects.select_related('product').order_by('-created_at')

    search = request.GET.get('q', '').strip()
    status_filter = request.GET.get('status', '').strip()
    rating_filter = request.GET.get('rating', '').strip()

    if search:
        qs = qs.filter(
            Q(user_name__icontains=search) |
            Q(comment__icontains=search) |
            Q(product__name__icontains=search) |
            Q(user_country__icontains=search)
        )
    if status_filter == 'approved':
        qs = qs.filter(is_approved=True)
    elif status_filter == 'pending':
        qs = qs.filter(is_approved=False)
    elif status_filter == 'featured':
        qs = qs.filter(is_featured=True)
    if rating_filter:
        try:
            qs = qs.filter(rating=int(rating_filter))
        except ValueError:
            pass

    total_count = qs.count()
    approved_count = Review.objects.filter(is_approved=True).count()
    pending_count = Review.objects.filter(is_approved=False).count()
    featured_count = Review.objects.filter(is_featured=True).count()
    avg_rating = Review.objects.aggregate(avg=Avg('rating'))['avg'] or 0

    context = {
        'admin_user': request.user,
        'active_page': 'reviews',
        'reviews': qs[:100],
        'total_count': total_count,
        'approved_count': approved_count,
        'pending_count': pending_count,
        'featured_count': featured_count,
        'avg_rating': round(avg_rating, 1),
        'search': search,
        'status_filter': status_filter,
        'rating_filter': rating_filter,
    }
    return render(request, 'admin/reviews.html', context)

# =========================================================
# PRODUCT DETAILS — public page + review submission
# =========================================================
from django.core.cache import cache
from django.core.validators import validate_email
from django.core.exceptions import ValidationError
from django.views.decorators.http import require_http_methods
import re

def _sanitize_text(value, max_len=200):
    """Strip control chars, trim, hard-cap length. Returns a safe string."""
    if value is None:
        return ''
    value = str(value)
    # Remove control chars (except \n, \t, \r) and null bytes
    value = re.sub(r'[\x00-\x08\x0B\x0C\x0E-\x1F\x7F]', '', value)
    value = value.strip()
    if len(value) > max_len:
        value = value[:max_len]
    return value

@require_http_methods(["GET", "POST"])
def product_details(request, pk):
    """Single product detail page + public review submission."""
    product = get_object_or_404(DigitalProduct, pk=pk, is_active=True)

    # ============================================================
    # POST — new review
    # ============================================================
    if request.method == 'POST':
        honeypot = (request.POST.get('website') or '').strip()
        if honeypot:
            return redirect(f"{request.path}?review=ok#reviews")

        captcha_ok = request.POST.get('captcha') == 'on'
        name    = _sanitize_text(request.POST.get('user_name'), 100)
        country = _sanitize_text(request.POST.get('user_country'), 100)
        comment = _sanitize_text(request.POST.get('comment'), 2000)
        rating_raw = (request.POST.get('rating') or '').strip()

        errors = []
        if not name or len(name) < 2:
            errors.append('يرجى إدخال اسمك (حرفين على الأقل).')
        if not comment or len(comment) < 5:
            errors.append('يرجى كتابة تعليق (5 أحرف على الأقل).')
        if not captcha_ok:
            errors.append('يرجى تأكيد أنك لست روبوتًا.')
        try:
            rating = int(rating_raw)
            if rating < 1 or rating > 5:
                raise ValueError
        except (TypeError, ValueError):
            errors.append('يرجى اختيار تقييم من 1 إلى 5 نجوم.')

        ip = (request.META.get('HTTP_X_FORWARDED_FOR') or '').split(',')[0].strip() \
             or request.META.get('REMOTE_ADDR', 'unknown')
        rate_key = f"review_rl:{ip}:{product.pk}"
        if cache.get(rate_key):
            errors.append('لقد أرسلت تقييمًا مؤخرًا. يرجى الانتظار قليلاً.')
        else:
            cache.set(rate_key, 1, 60)

        if comment and Review.objects.filter(
            product=product, comment__iexact=comment
        ).exists():
            errors.append('هذا التعليق موجود بالفعل.')

        if errors:
            from django.contrib import messages
            for e in errors:
                messages.error(request, e)
            return redirect(f"{request.path}#reviews")

        try:
            Review.objects.create(
                product=product,
                user_name=name,
                user_country=country,
                rating=rating,
                comment=comment,
                is_approved=True,
                is_featured=False,
            )
            from django.contrib import messages
            messages.success(request, '✅ شكرًا لك! تم نشر تقييمك بنجاح.')
        except Exception:
            from django.contrib import messages
            messages.error(request, 'حدث خطأ أثناء حفظ التقييم. حاول مجددًا.')

        return redirect(f"{request.path}?review=ok#reviews")

    # ============================================================
    # GET — render page
    # ============================================================
    similar_products = (
        DigitalProduct.objects
        .filter(category=product.category, is_active=True)
        .exclude(pk=product.pk)
        .order_by('-popularity_score')[:3]
    )

    product_images = product.get_all_images  # property → list

    reviews_qs = product.reviews.filter(is_approved=True).order_by('-created_at')

    # ✅ FIX #1: تحويل كل القيم لـ أنواع Python بدائية (int/str/float)
    #    لأن DjangoJSONEncoder مش بيعرف يتعامل مع بعض الـ types في json_script
    reviews_data = []
    for r in reviews_qs:
        reviews_data.append({
            'user_name': str(r.user_name or ''),
            'user_country': str(r.user_country or ''),
            'user_initials': str(r.user_initials or (r.user_name or '?')[:2].upper()),
            'rating': int(r.rating or 0),
            'comment': str(r.comment or ''),
            'created_at_display': r.created_at.strftime('%b %Y') if r.created_at else '',
        })

    product_reviews_json = reviews_data

    # ✅ FIX #2: star_percentages بمفاتيح string لضمان قراءتها في القالب
    total = reviews_qs.count()
    if total > 0:
        counts = {i: reviews_qs.filter(rating=i).count() for i in range(1, 6)}
        star_percentages = {str(i): round(counts[i] * 100 / total, 0) for i in range(1, 6)}
    else:
        star_percentages = {str(i): 0 for i in range(1, 6)}

    # ✅ FIX #3: average_rating كـ float عشان المقارنة في القالب تشتغل
    avg_rating_float = float(product.average_rating or 0)

    return render(request, 'features/product_detail.html', {
        'product': product,
        'similar_products': similar_products,
        'product_images': product_images,
        'product_reviews_json': product_reviews_json,
        'star_percentages': star_percentages,
        'reviews_total': total,
        'avg_rating_float': avg_rating_float,
        'review_count_db': total,
    })
def payment(request):
    """Payment page — supports ?product=<id> AND ?plan=starter|scholar|unlimited."""
    product_id = request.GET.get('product')
    plan_slug = request.GET.get('plan')

    product = None
    plan = None

    # Plan definitions
    PLAN_DEFS = {
        'starter': {
            'slug': 'starter',
            'name': 'Starter Access',
            'price': 5000,
            'currency': 'MRU',
            'features': [
                'Full access to 3 premium digital products of your choice',
                'WhatsApp consultation — ask your questions directly, get real answers',
                'Guides, templates and checklists — all in one place',
                'Lifetime access to the guides you receive',
            ],
        },
        'scholar': {
            'slug': 'scholar',
            'name': 'Scholar Access',
            'price': 10000,
            'currency': 'MRU',
            'features': [
                'Everything in Starter — 3 premium products + WhatsApp consultation',
                'Live Google Meet consultation — we review your scholarship file together',
                'Detailed scholarship database access — curated, verified opportunities',
                'Personal guidance on your application, CV and motivation letter',
            ],
        },
        'unlimited': {
            'slug': 'unlimited',
            'name': 'Unlimited Access',
            'price': 15000,
            'currency': 'MRU',
            'features': [
                'Unlimited access to every digital product in the store',
                'Every new product released while you\'re a member — free',
                'Everything in Scholar — Google Meet + scholarship database',
                'Priority WhatsApp support — fast-tracked answers',
                'Direct help boosting your scholarship application',
            ],
        },
    }

    if product_id:
        product = DigitalProduct.objects.filter(
            pk=product_id, is_active=True
        ).select_related('category').first()

    if plan_slug and plan_slug in PLAN_DEFS:
        plan = PLAN_DEFS[plan_slug]
        plan['price_formatted'] = f"{plan['price']:,}"

    # Fallback: featured product if neither given
    if not product and not plan:
        product = (
            DigitalProduct.objects
            .filter(is_active=True, is_featured=True)
            .order_by('-popularity_score')
            .first()
        )

    site_settings = SiteSettings.objects.first()

    return render(request, 'features/payment.html', {
        'product': product,
        'plan': plan,
        'site_settings': site_settings,
    })
# =========================================================
# ADMIN VIEWS
# =========================================================

# =========================================================
# ADMIN VIEWS
# =========================================================

@require_http_methods(["GET", "POST"])
def admin_login(request):
    """Admin login — authenticates against Django's User model."""
    # If already logged in, go straight to the dashboard
    if request.user.is_authenticated:
        return redirect('core:admin_dashboard')

    error_message = None

    if request.method == 'POST':
        identifier = (request.POST.get('email') or '').strip()
        password = request.POST.get('password') or ''
        remember = request.POST.get('remember') == 'on'

        # Try username first, then email
        user = authenticate(request, username=identifier, password=password)
        if user is None:
            # Try with email
            from django.contrib.auth import get_user_model
            User = get_user_model()
            try:
                u = User.objects.get(email__iexact=identifier)
                user = authenticate(request, username=u.username, password=password)
            except User.DoesNotExist:
                user = None

        if user is not None and user.is_staff:
            login(request, user)
            if not remember:
                # Session expires when browser closes
                request.session.set_expiry(0)
            return redirect('core:admin_dashboard')
        else:
            if user is not None and not user.is_staff:
                error_message = 'This account does not have admin access.'
            else:
                error_message = 'Invalid email or password.'

    return render(request, 'admin/login.html', {
        'error_message': error_message,
    })

@login_required(login_url='core:admin_login')
def admin_dashboard(request):
    """Admin dashboard — fully course-focused."""
    from .models import (
        Course, Module, Lesson, CoursePayment, CourseAccess,
        LessonProgress, LessonQuiz, QuizAttempt, QuizQuestion,
        PaymentMethod, User, Review, FAQ,
    )
    from django.db.models import Count, Sum, Q, Avg, F
    from django.utils import timezone
    from datetime import timedelta

    now = timezone.now()
    last_30 = now - timedelta(days=30)
    last_7 = now - timedelta(days=7)

    # ============================================================
    # CORE COURSE COUNTS
    # ============================================================
    total_courses = Course.objects.count()
    active_courses = Course.objects.filter(is_active=True).count()
    open_courses = Course.objects.filter(is_active=True, is_open=True).count()

    total_modules = Module.objects.count()
    published_modules = Module.objects.filter(is_published=True).count()

    total_lessons = Lesson.objects.count()
    open_lessons = Lesson.objects.filter(is_open=True).count()
    preview_lessons = Lesson.objects.filter(is_preview=True).count()

    total_quizzes = LessonQuiz.objects.filter(is_active=True).count()
    total_quiz_questions = QuizQuestion.objects.count()

    # ============================================================
    # STUDENTS & ENROLLMENTS
    # ============================================================
    total_students = User.objects.filter(role='student').count()
    active_enrollments = CourseAccess.objects.filter(is_active=True).count()
    unique_enrolled_students = (
        CourseAccess.objects.filter(is_active=True)
        .values('user').distinct().count()
    )
    new_enrollments_7d = CourseAccess.objects.filter(
        granted_at__gte=last_7, is_active=True
    ).count()
    new_enrollments_30d = CourseAccess.objects.filter(
        granted_at__gte=last_30, is_active=True
    ).count()

    # Expiring access (within next 14 days)
    expiring_soon = CourseAccess.objects.filter(
        is_active=True,
        expires_at__isnull=False,
        expires_at__lte=now + timedelta(days=14),
        expires_at__gte=now,
    ).count()

    expired_access = CourseAccess.objects.filter(
        is_active=True,
        expires_at__isnull=False,
        expires_at__lt=now,
    ).count()

    # ============================================================
    # COURSE PAYMENTS & REVENUE
    # ============================================================
    course_payments = CoursePayment.objects.all()
    total_course_payments = course_payments.count()
    pending_course_payments = course_payments.filter(status='pending').count()
    confirmed_course_payments = course_payments.filter(status='confirmed').count()
    completed_course_payments = course_payments.filter(status='completed').count()
    failed_course_payments = course_payments.filter(status='failed').count()

    # Revenue (only completed/confirmed count as real revenue)
    revenue_total = (
        course_payments.filter(status__in=['completed', 'confirmed'])
        .aggregate(total=Sum('amount'))['total'] or 0
    )
    revenue_pending = (
        course_payments.filter(status='pending')
        .aggregate(total=Sum('amount'))['total'] or 0
    )
    revenue_30d = (
        course_payments.filter(
            status__in=['completed', 'confirmed'],
            order_date__gte=last_30
        ).aggregate(total=Sum('amount'))['total'] or 0
    )
    revenue_7d = (
        course_payments.filter(
            status__in=['completed', 'confirmed'],
            order_date__gte=last_7
        ).aggregate(total=Sum('amount'))['total'] or 0
    )
    avg_order_value = (
        revenue_total / completed_course_payments
        if completed_course_payments else 0
    )

    # Payment method split
    method_split = (
        course_payments.filter(status__in=['completed', 'confirmed'])
        .values('method_type')
        .annotate(count=Count('id'), total=Sum('amount'))
        .order_by('-count')
    )

    # ============================================================
    # RECENT LISTS
    # ============================================================
    recent_course_payments = (
        course_payments
        .select_related('course', 'method', 'user')
        .order_by('-order_date')[:8]
    )

    recent_enrollments = (
        CourseAccess.objects
        .filter(is_active=True)
        .select_related('user', 'course')
        .order_by('-granted_at')[:8]
    )

    recent_quiz_attempts = (
        QuizAttempt.objects
        .select_related('user', 'quiz', 'quiz__lesson')
        .order_by('-started_at')[:8]
    )

    # ============================================================
    # TOP COURSES (by enrollments + revenue)
    # ============================================================
    top_courses = (
        Course.objects
        .filter(is_active=True)
        .annotate(
            student_count=Count('user_access', filter=Q(user_access__is_active=True)),
            lesson_count=Count('modules__lessons', distinct=True),
            revenue=Sum(
                'payments__amount',
                filter=Q(payments__status__in=['completed', 'confirmed'])
            ),
        )
        .order_by('-student_count', '-revenue')[:6]
    )

    # ============================================================
    # COURSE-LEVEL PROGRESS (aggregate per course)
    # ============================================================
    # Completion rate = completed lessons / (total lessons × enrolled students)
    course_progress = []
    for c in Course.objects.filter(is_active=True).annotate(
        student_count=Count('user_access', filter=Q(user_access__is_active=True)),
        lesson_count=Count('modules__lessons', distinct=True),
    ).order_by('-student_count')[:6]:
        completed = LessonProgress.objects.filter(
            lesson__module__course=c, is_completed=True
        ).count()
        possible = c.student_count * c.lesson_count
        pct = round((completed / possible) * 100, 1) if possible else 0
        course_progress.append({
            'course': c,
            'completed': completed,
            'possible': possible,
            'pct': pct,
        })

    # ============================================================
    # QUIZ ANALYTICS
    # ============================================================
    total_quiz_attempts = QuizAttempt.objects.count()
    passed_attempts = QuizAttempt.objects.filter(passed=True).count()
    quiz_pass_rate = (
        round((passed_attempts / total_quiz_attempts) * 100, 1)
        if total_quiz_attempts else 0
    )
    avg_quiz_score = (
        QuizAttempt.objects.aggregate(avg=Avg('score_percentage'))['avg'] or 0
    )
    avg_quiz_score = round(avg_quiz_score, 1)

    # ============================================================
    # STUDENT PROGRESS OVERVIEW
    # ============================================================
    total_lesson_progress = LessonProgress.objects.count()
    completed_lessons_total = LessonProgress.objects.filter(
        is_completed=True
    ).count()
    quiz_passed_progress = LessonProgress.objects.filter(
        quiz_passed=True
    ).count()

    # Top students (by completed lessons)
    top_students = (
        User.objects
        .filter(role='student')
        .annotate(
            completed=Count(
                'lesson_progress',
                filter=Q(lesson_progress__is_completed=True)
            ),
            quizzes_passed=Count(
                'lesson_progress',
                filter=Q(lesson_progress__quiz_passed=True)
            ),
        )
        .filter(completed__gt=0)
        .order_by('-completed', '-quizzes_passed')[:6]
    )

    # ============================================================
    # REVENUE CHART — last 6 months
    # ============================================================
    revenue_by_month = []
    for i in range(5, -1, -1):
        month_start = (now.replace(day=1) - timedelta(days=i * 30)).replace(day=1)
        month_end = (month_start + timedelta(days=32)).replace(day=1)
        total = (
            course_payments.filter(
                status__in=['completed', 'confirmed'],
                order_date__gte=month_start,
                order_date__lt=month_end,
            ).aggregate(s=Sum('amount'))['s'] or 0
        )
        revenue_by_month.append({
            'label': month_start.strftime('%b'),
            'value': float(total),
        })

    # ============================================================
    # MISC (kept minimal — reviews & FAQs only)
    # ============================================================
    total_reviews = Review.objects.filter(is_approved=True).count()
    total_faqs = FAQ.objects.filter(is_active=True).count()

    recent_reviews = (
        Review.objects.filter(is_approved=True)
        .select_related('product')
        .order_by('-created_at')[:3]
    )

    context = {
        # Course structure
        'total_courses': total_courses,
        'active_courses': active_courses,
        'open_courses': open_courses,
        'total_modules': total_modules,
        'published_modules': published_modules,
        'total_lessons': total_lessons,
        'open_lessons': open_lessons,
        'preview_lessons': preview_lessons,
        'total_quizzes': total_quizzes,
        'total_quiz_questions': total_quiz_questions,

        # Students & enrollments
        'total_students': total_students,
        'active_enrollments': active_enrollments,
        'unique_enrolled_students': unique_enrolled_students,
        'new_enrollments_7d': new_enrollments_7d,
        'new_enrollments_30d': new_enrollments_30d,
        'expiring_soon': expiring_soon,
        'expired_access': expired_access,

        # Payments & revenue
        'total_course_payments': total_course_payments,
        'pending_course_payments': pending_course_payments,
        'confirmed_course_payments': confirmed_course_payments,
        'completed_course_payments': completed_course_payments,
        'failed_course_payments': failed_course_payments,
        'revenue_total': revenue_total,
        'revenue_pending': revenue_pending,
        'revenue_30d': revenue_30d,
        'revenue_7d': revenue_7d,
        'avg_order_value': avg_order_value,
        'method_split': method_split,

        # Recent lists
        'recent_course_payments': recent_course_payments,
        'recent_enrollments': recent_enrollments,
        'recent_quiz_attempts': recent_quiz_attempts,

        # Top / progress
        'top_courses': top_courses,
        'course_progress': course_progress,
        'top_students': top_students,

        # Quiz analytics
        'total_quiz_attempts': total_quiz_attempts,
        'passed_attempts': passed_attempts,
        'quiz_pass_rate': quiz_pass_rate,
        'avg_quiz_score': avg_quiz_score,

        # Progress overview
        'total_lesson_progress': total_lesson_progress,
        'completed_lessons_total': completed_lessons_total,
        'quiz_passed_progress': quiz_passed_progress,

        # Chart
        'revenue_by_month': revenue_by_month,

        # Misc
        'total_reviews': total_reviews,
        'total_faqs': total_faqs,
        'recent_reviews': recent_reviews,

        # Admin
        'admin_user': request.user,
    }
    return render(request, 'admin/dashboard.html', context)

@login_required(login_url='core:admin_login')
def admin_logout(request):
    """Logout and redirect to login page."""
    logout(request)
    return redirect('core:admin_login')

# =========================================================
# ADMIN PRODUCTS — Create / Update / Delete + Cloudinary
# =========================================================
@login_required(login_url='core:admin_login')
def admin_products(request):
    """Admin products management — CRUD on DigitalProduct with Cloudinary uploads.

    Image upload strategy (same as payments page):
      - JS uploads each picked image to Cloudinary and stores the URL in a hidden input
        (image_1_url / image_2_url / image_3_url).
      - Server falls back to multipart upload if a URL is missing but a file was sent.
    """
    import cloudinary.uploader
    from django.contrib import messages
    from decimal import Decimal, InvalidOperation

    # ============================================================
    # POST — create / update / delete
    # ============================================================
    if request.method == 'POST':
        action = (request.POST.get('action') or 'save').strip().lower()

        # ---------- DELETE ----------
        if action == 'delete':
            product_id = request.POST.get('product_id')
            try:
                prod = DigitalProduct.objects.get(pk=product_id)
                name = prod.name
                prod.delete()
                messages.success(request, f'🗑️ Product "{name}" deleted.')
            except DigitalProduct.DoesNotExist:
                messages.error(request, 'Product not found.')
            return redirect('core:admin_products')

        # ---------- Gather fields ----------
        product_id       = (request.POST.get('product_id') or '').strip()
        name             = (request.POST.get('name') or '').strip()
        category_id      = request.POST.get('category_id')
        price_raw        = (request.POST.get('price') or '0').strip()
        old_price_raw    = (request.POST.get('old_price') or '').strip()
        description      = (request.POST.get('description') or '').strip()
        language         = (request.POST.get('language') or 'English, Arabic').strip()
        format_info      = (request.POST.get('format_info') or 'PDF + editable DOCX').strip()
        pages_raw        = (request.POST.get('pages') or '').strip()
        included_raw     = (request.POST.get('included_files') or '').strip()
        gradient_start   = (request.POST.get('gradient_start') or '#F97316').strip()
        gradient_end     = (request.POST.get('gradient_end') or '#FB923C').strip()
        is_active        = request.POST.get('is_active') == 'on'
        is_featured      = request.POST.get('is_featured') == 'on'
        is_bestseller    = request.POST.get('is_bestseller') == 'on'

        # Features — one per line
        features_text = (request.POST.get('features') or '').strip()
        features = [f.strip() for f in features_text.split('\n') if f.strip()] if features_text else []

        # ---------- Parse numbers ----------
        try:
            price = Decimal(price_raw or '0')
            if price < 0:
                price = Decimal('0')
        except (InvalidOperation, ValueError):
            price = Decimal('0')

        old_price = None
        if old_price_raw:
            try:
                op = Decimal(old_price_raw)
                old_price = op if op >= 0 else None
            except (InvalidOperation, ValueError):
                old_price = None

        pages_val = None
        if pages_raw.isdigit():
            pages_val = int(pages_raw)

        included_files_val = None
        if included_raw.isdigit():
            included_files_val = int(included_raw)

        # ---------- Image URLs (from JS upload) ----------
        image_1_url = (request.POST.get('image_1_url') or '').strip()
        image_2_url = (request.POST.get('image_2_url') or '').strip()
        image_3_url = (request.POST.get('image_3_url') or '').strip()

        # ---------- Server-side fallback for images ----------
        def server_upload(field_name, current_url):
            """If JS didn't provide a URL, try the multipart file."""
            if current_url:
                return current_url
            f = request.FILES.get(field_name)
            if not f:
                return current_url
            try:
                result = cloudinary.uploader.upload(
                    f,
                    folder='mourischolar/products',
                    resource_type='image',
                )
                return result.get('secure_url', '') or current_url
            except Exception as e:
                messages.error(request, f'⚠️ فشل رفع {field_name}: {e}')
                return current_url

        image_1_url = server_upload('image_1', image_1_url)
        image_2_url = server_upload('image_2', image_2_url)
        image_3_url = server_upload('image_3', image_3_url)

        # ---------- Validation ----------
        if not name:
            messages.error(request, 'Product name is required.')
            return redirect('core:admin_products')
        if not category_id:
            messages.error(request, 'Please choose a category.')
            return redirect('core:admin_products')

        # ============================================================
        # Save
        # ============================================================
        try:
            category = Category.objects.get(pk=category_id)

            fields = {
                'name': name,
                'category': category,
                'price': price,
                'old_price': old_price,
                'description': description,
                'language': language,
                'format_info': format_info,
                'features': features,
                'gradient_start': gradient_start,
                'gradient_end': gradient_end,
                'is_active': is_active,
                'is_featured': is_featured,
                'is_bestseller': is_bestseller,
            }
            if pages_val is not None:
                fields['pages'] = pages_val
            if included_files_val is not None:
                fields['included_files'] = included_files_val
            if image_1_url:
                fields['image_1_url'] = image_1_url
            if image_2_url:
                fields['image_2_url'] = image_2_url
            if image_3_url:
                fields['image_3_url'] = image_3_url

            if product_id:
                # ---------- UPDATE ----------
                prod = DigitalProduct.objects.get(pk=product_id)
                for k, v in fields.items():
                    setattr(prod, k, v)
                prod.save()
                messages.success(request, f'✅ Product "{name}" updated.')
            else:
                # ---------- CREATE ----------
                prod = DigitalProduct.objects.create(**fields)
                messages.success(request, f'✅ Product "{name}" created.')

        except Category.DoesNotExist:
            messages.error(request, 'Selected category not found.')
        except DigitalProduct.DoesNotExist:
            messages.error(request, 'Product not found.')
        except Exception as e:
            messages.error(request, f'Could not save product: {e}')

        return redirect('core:admin_products')

    # ============================================================
    # GET — list + filters
    # ============================================================
    qs = DigitalProduct.objects.select_related('category').order_by('-created_at')

    search          = (request.GET.get('q') or '').strip()
    category_filter = (request.GET.get('category') or '').strip()
    status_filter   = (request.GET.get('status') or '').strip()

    if search:
        qs = qs.filter(Q(name__icontains=search) | Q(description__icontains=search))
    if category_filter:
        qs = qs.filter(category__slug=category_filter)
    if status_filter == 'published':
        qs = qs.filter(is_active=True)
    elif status_filter == 'draft':
        qs = qs.filter(is_active=False)

    total_count = qs.count()
    categories  = Category.objects.all().order_by('name')

    context = {
        'admin_user': request.user,
        'active_page': 'products',
        'products': qs[:100],
        'total_count': total_count,
        'categories': categories,
        'search': search,
        'category_filter': category_filter,
        'status_filter': status_filter,
    }
    return render(request, 'admin/products.html', context)
# =========================================================
# ADMIN PAYMENTS — Create / Update / Delete + Cloudinary
# =========================================================
@login_required(login_url='core:admin_login')
def admin_payments(request):
    """Payments management — create, update, delete + Cloudinary upload for screenshots.

    Supports:
      POST action=create  → new Payment
      POST action=update  → edit existing (payment_id required)
      POST action=delete  → remove one payment
      GET  ?edit=<id>     → pre-fill drawer with that payment for editing
    Screenshot: JS uploads to Cloudinary and posts `screenshot_url`.
               Server-side fallback: multipart `screenshot` if URL is missing.
    """
    import cloudinary.uploader
    from django.contrib import messages
    from decimal import Decimal, InvalidOperation

    # ============================================================
    # POST — create / update / delete
    # ============================================================
    if request.method == 'POST':
        action = (request.POST.get('action') or 'create').strip().lower()

        # ---------- DELETE ----------
        if action == 'delete':
            payment_id = request.POST.get('payment_id')
            try:
                pay = Payment.objects.get(pk=payment_id)
                label = f"Payment #{pay.id} ({pay.customer_name})"
                pay.delete()
                messages.success(request, f'🗑️ {label} deleted.')
            except Payment.DoesNotExist:
                messages.error(request, 'Payment not found.')
            return redirect('core:admin_payments')

        # ---------- Gather POST fields ----------
        payment_id        = (request.POST.get('payment_id') or '').strip()
        customer_name     = (request.POST.get('customer_name') or '').strip()
        customer_phone    = (request.POST.get('customer_phone') or '').strip()
        customer_country  = (request.POST.get('customer_country') or '').strip()
        product_id        = request.POST.get('product_id')
        amount_raw        = (request.POST.get('amount') or '0').strip()
        method_type       = (request.POST.get('method_type') or 'mauritania').strip()
        status            = (request.POST.get('status') or 'pending').strip()
        payment_reference = (request.POST.get('payment_reference') or '').strip()
        admin_notes       = (request.POST.get('admin_notes') or '').strip()
        is_delivered      = request.POST.get('is_delivered') == 'on'

        # ---------- Parse amount (MRU) ----------
        try:
            amount_dec = Decimal(amount_raw or '0')
            if amount_dec < 0:
                amount_dec = Decimal('0')
        except (InvalidOperation, ValueError):
            amount_dec = Decimal('0')

        # ---------- Screenshot URL from JS ----------
        screenshot_url = (request.POST.get('screenshot_url') or '').strip()

        # ---------- Server-side fallback ----------
        uploaded_file = request.FILES.get('screenshot')
        if not screenshot_url and uploaded_file:
            try:
                result = cloudinary.uploader.upload(
                    uploaded_file,
                    folder='mourischolar/payments',
                    resource_type='image',
                )
                screenshot_url = result.get('secure_url', '')
            except Exception as e:
                err_text = str(e)
                if 'stale' in err_text.lower():
                    messages.error(request, '⚠️ ساعة جهازك غير متزامنة مع Cloudinary.')
                elif 'invalid image' in err_text.lower() or 'not a valid' in err_text.lower():
                    messages.error(request, '⚠️ الملف ليس صورة صالحة.')
                else:
                    messages.error(request, f'⚠️ فشل رفع الصورة: {err_text}')

        # ---------- Validation ----------
        if not customer_name:
            messages.error(request, 'Customer name is required.')
            return redirect('core:admin_payments')
        if not product_id:
            messages.error(request, 'Please choose a product.')
            return redirect('core:admin_payments')
        if amount_dec <= 0:
            messages.error(request, 'Amount must be greater than 0 MRU.')
            return redirect('core:admin_payments')

        # ============================================================
        # Save
        # ============================================================
        try:
            product = DigitalProduct.objects.get(pk=product_id)

            # Build clean notes preserving [DELIVERED] flag
            notes_clean = admin_notes.replace('[DELIVERED]', '').strip()
            if is_delivered:
                notes_clean = (notes_clean + '\n[DELIVERED]').strip()

            if payment_id:
                # ---------- UPDATE ----------
                pay = Payment.objects.get(pk=payment_id)
                pay.product           = product
                pay.customer_name     = customer_name
                pay.customer_phone    = customer_phone
                pay.customer_country  = customer_country
                pay.method_type       = method_type
                pay.amount            = amount_dec
                pay.payment_reference = payment_reference
                pay.status            = status
                pay.admin_notes       = notes_clean

                # Only overwrite screenshot if a new one was provided
                if screenshot_url:
                    pay.screenshot_url = screenshot_url

                pay.save()
                messages.success(request, f'✅ Payment #{pay.id} updated.')
            else:
                # ---------- CREATE ----------
                pay = Payment.objects.create(
                    product=product,
                    user=request.user,
                    customer_name=customer_name,
                    customer_phone=customer_phone,
                    customer_country=customer_country,
                    method_type=method_type,
                    amount=amount_dec,
                    screenshot_url=screenshot_url,
                    payment_reference=payment_reference,
                    admin_notes=notes_clean,
                    status=status,
                )
                messages.success(request, f'✅ Payment #{pay.id} created.')

        except DigitalProduct.DoesNotExist:
            messages.error(request, 'Selected product not found.')
        except Payment.DoesNotExist:
            messages.error(request, 'Payment not found.')
        except Exception as e:
            messages.error(request, f'Could not save payment: {e}')

        return redirect('core:admin_payments')

    # ============================================================
    # GET — list + filters + optional edit pre-fill
    # ============================================================
    qs = Payment.objects.select_related('product', 'method', 'user').order_by('-order_date')

    search        = (request.GET.get('q') or '').strip()
    status_filter = (request.GET.get('status') or '').strip()
    method_filter = (request.GET.get('method_type') or '').strip()

    if search:
        qs = qs.filter(
            Q(customer_name__icontains=search) |
            Q(customer_phone__icontains=search) |
            Q(product__name__icontains=search) |
            Q(payment_reference__icontains=search)
        )
    if status_filter:
        qs = qs.filter(status=status_filter)
    if method_filter:
        qs = qs.filter(method_type=method_filter)

    total_amount        = qs.aggregate(total=Sum('amount'))['total'] or Decimal('0')
    total_count         = qs.count()
    completed_count     = qs.filter(status='completed').count()
    pending_count       = qs.filter(status='pending').count()
    delivered_count     = qs.filter(admin_notes__contains='[DELIVERED]').count()
    not_delivered_count = total_count - delivered_count

    products = DigitalProduct.objects.filter(is_active=True).order_by('name')

    # ---------- Edit pre-fill (optional ?edit=<id>) ----------
    edit_payment = None
    edit_id = (request.GET.get('edit') or '').strip()
    if edit_id.isdigit():
        edit_payment = Payment.objects.filter(pk=int(edit_id)).first()

    context = {
        'admin_user': request.user,
        'active_page': 'payments',
        'payments': qs[:100],
        'total_amount': total_amount,
        'total_count': total_count,
        'completed_count': completed_count,
        'pending_count': pending_count,
        'delivered_count': delivered_count,
        'not_delivered_count': not_delivered_count,
        'products': products,
        'search': search,
        'status_filter': status_filter,
        'method_filter': method_filter,
        'edit_payment': edit_payment,     # ← NEW
    }
    return render(request, 'admin/payments.html', context)
@login_required(login_url='core:admin_login')
def admin_statistics(request):
    """Analytics dashboard — all numbers from DB."""
    from datetime import timedelta
    from django.utils import timezone
    from decimal import Decimal
    from .models import (
        DigitalProduct, Review, Payment, PaymentMethod,
        Course, Lesson, CoursePayment, CourseAccess,
    )

    now = timezone.now()
    thirty_days_ago = now - timedelta(days=30)

    # ---------- Overall numbers ----------
    total_products = DigitalProduct.objects.filter(is_active=True).count()
    total_reviews = Review.objects.count()
    total_payments = Payment.objects.count()
    total_revenue = Payment.objects.filter(
        status__in=['completed', 'confirmed']
    ).aggregate(total=Sum('amount'))['total'] or Decimal('0')

    # ---------- Last 30 days ----------
    payments_30d = Payment.objects.filter(order_date__gte=thirty_days_ago)
    revenue_30d = payments_30d.filter(
        status__in=['completed', 'confirmed']
    ).aggregate(total=Sum('amount'))['total'] or Decimal('0')
    orders_30d = payments_30d.count()

    # ---------- Status breakdown ----------
    status_breakdown = []
    for code, label in Payment.PAYMENT_STATUS:
        count = Payment.objects.filter(status=code).count()
        if count:
            status_breakdown.append({'code': code, 'label': label, 'count': count})

    # ---------- Method breakdown ----------
    method_breakdown = []
    for code, label in PaymentMethod.METHOD_TYPES:
        count = Payment.objects.filter(method_type=code).count()
        if count:
            method_breakdown.append({'code': code, 'label': label, 'count': count})

    # ---------- Top products by orders ----------
    top_products = (
        DigitalProduct.objects
        .filter(is_active=True)
        .annotate(order_count=Count('payments'))
        .order_by('-order_count')[:5]
    )

    # ---------- Top products by revenue ----------
    top_by_revenue = (
        DigitalProduct.objects
        .filter(is_active=True)
        .annotate(revenue=Sum('payments__amount'))
        .order_by('-revenue')[:5]
    )

    # ---------- Rating distribution ----------
    rating_distribution = []
    for i in range(5, 0, -1):
        c = Review.objects.filter(rating=i).count()
        rating_distribution.append({'rating': i, 'count': c})

    # ---------- Monthly revenue (last 6 months) ----------
    monthly_revenue = []
    for months_back in range(5, -1, -1):
        target = now - timedelta(days=30 * months_back)
        month_start = target.replace(day=1, hour=0, minute=0, second=0, microsecond=0)
        if month_start.month == 12:
            next_month = month_start.replace(year=month_start.year + 1, month=1)
        else:
            next_month = month_start.replace(month=month_start.month + 1)
        rev = Payment.objects.filter(
            order_date__gte=month_start,
            order_date__lt=next_month,
            status__in=['completed', 'confirmed'],
        ).aggregate(total=Sum('amount'))['total'] or Decimal('0')
        monthly_revenue.append({
            'label': month_start.strftime('%b'),
            'value': float(rev),
        })

    # ---------- Recent payments ----------
    recent_payments = (
        Payment.objects.select_related('product')
        .order_by('-order_date')[:5]
    )

    # ---------- Top countries ----------
    top_countries = (
        Payment.objects.exclude(customer_country='')
        .values('customer_country')
        .annotate(count=Count('id'))
        .order_by('-count')[:5]
    )

    # ============================================================
    # COURSE STATS — NEW
    # ============================================================
    total_courses = Course.objects.filter(is_active=True).count()
    total_open_courses = Course.objects.filter(is_active=True, is_open=True).count()
    total_lessons = Lesson.objects.count()
    total_course_students = CourseAccess.objects.filter(is_active=True).values('user').distinct().count()

    # Course payments
    course_payments_qs = CoursePayment.objects.all()
    total_course_payments = course_payments_qs.count()
    total_course_revenue = course_payments_qs.filter(
        status__in=['completed', 'confirmed']
    ).aggregate(total=Sum('amount'))['total'] or Decimal('0')

    # Course revenue last 30 days
    course_payments_30d = course_payments_qs.filter(order_date__gte=thirty_days_ago)
    course_revenue_30d = course_payments_30d.filter(
        status__in=['completed', 'confirmed']
    ).aggregate(total=Sum('amount'))['total'] or Decimal('0')
    course_orders_30d = course_payments_30d.count()

    # Course payment status breakdown
    course_status_breakdown = []
    for code, label in Payment.PAYMENT_STATUS:
        count = course_payments_qs.filter(status=code).count()
        if count:
            course_status_breakdown.append({'code': code, 'label': label, 'count': count})

    # Course payment method breakdown
    course_method_breakdown = []
    for code, label in PaymentMethod.METHOD_TYPES:
        count = course_payments_qs.filter(method_type=code).count()
        if count:
            course_method_breakdown.append({'code': code, 'label': label, 'count': count})

    # Top courses by students
    top_courses_by_students = (
        Course.objects
        .filter(is_active=True)
        .annotate(student_count=Count('user_access'))
        .order_by('-student_count')[:5]
    )

    # Top courses by revenue
    top_courses_by_revenue = (
        Course.objects
        .filter(is_active=True)
        .annotate(revenue=Sum('payments__amount'))
        .order_by('-revenue')[:5]
    )

    # Monthly course revenue (last 6 months)
    course_monthly_revenue = []
    for months_back in range(5, -1, -1):
        target = now - timedelta(days=30 * months_back)
        month_start = target.replace(day=1, hour=0, minute=0, second=0, microsecond=0)
        if month_start.month == 12:
            next_month = month_start.replace(year=month_start.year + 1, month=1)
        else:
            next_month = month_start.replace(month=month_start.month + 1)
        rev = course_payments_qs.filter(
            order_date__gte=month_start,
            order_date__lt=next_month,
            status__in=['completed', 'confirmed'],
        ).aggregate(total=Sum('amount'))['total'] or Decimal('0')
        course_monthly_revenue.append({
            'label': month_start.strftime('%b'),
            'value': float(rev),
        })

    # Recent course payments
    recent_course_payments = (
        CoursePayment.objects.select_related('course')
        .order_by('-order_date')[:5]
    )

    # Top countries (course payments)
    top_course_countries = (
        course_payments_qs.exclude(customer_country='')
        .values('customer_country')
        .annotate(count=Count('id'))
        .order_by('-count')[:5]
    )

    context = {
        'admin_user': request.user,
        'active_page': 'statistics',
        # Product stats
        'total_products': total_products,
        'total_reviews': total_reviews,
        'total_payments': total_payments,
        'total_revenue': total_revenue,
        'revenue_30d': revenue_30d,
        'orders_30d': orders_30d,
        'status_breakdown': status_breakdown,
        'method_breakdown': method_breakdown,
        'top_products': top_products,
        'top_by_revenue': top_by_revenue,
        'rating_distribution': rating_distribution,
        'monthly_revenue': monthly_revenue,
        'recent_payments': recent_payments,
        'top_countries': top_countries,
        # Course stats — NEW
        'total_courses': total_courses,
        'total_open_courses': total_open_courses,
        'total_lessons': total_lessons,
        'total_course_students': total_course_students,
        'total_course_payments': total_course_payments,
        'total_course_revenue': total_course_revenue,
        'course_revenue_30d': course_revenue_30d,
        'course_orders_30d': course_orders_30d,
        'course_status_breakdown': course_status_breakdown,
        'course_method_breakdown': course_method_breakdown,
        'top_courses_by_students': top_courses_by_students,
        'top_courses_by_revenue': top_courses_by_revenue,
        'course_monthly_revenue': course_monthly_revenue,
        'recent_course_payments': recent_course_payments,
        'top_course_countries': top_course_countries,
    }
    return render(request, 'admin/statistics.html', context)


@login_required(login_url='core:admin_login')
def admin_profile(request):
    return render(request, 'admin/profile.html', {
        'admin_user': request.user,
        'active_page': 'profile',
    })
# =========================================================
# ADMIN COURSES — Real DB-powered course management
# =========================================================
@login_required(login_url='core:admin_login')
def admin_courses(request):
    """
    Admin course management — fully dynamic from the Course model.
    POST actions: create / update / delete / duplicate / archive / restore
    GET: list view with stats
    """
    import cloudinary.uploader
    from django.contrib import messages
    from django.utils.text import slugify
    from decimal import Decimal, InvalidOperation
    from .models import Course, Module, Lesson, CourseAccess

    # ============================================================
    # POST — create / update / delete / duplicate / archive
    # ============================================================
    if request.method == 'POST':
        action = (request.POST.get('action') or 'save').strip().lower()

        # ---------- DELETE ----------
        if action == 'delete':
            course_id = request.POST.get('course_id')
            try:
                c = Course.objects.get(pk=course_id)
                title = c.title
                c.delete()
                messages.success(request, f'🗑️ Course "{title}" deleted.')
            except Course.DoesNotExist:
                messages.error(request, 'Course not found.')
            return redirect('core:admin_courses')

        # ---------- DUPLICATE ----------
        if action == 'duplicate':
            course_id = request.POST.get('course_id')
            try:
                original = Course.objects.get(pk=course_id)
                # Clone course
                clone = Course.objects.create(
                    title=f"{original.title} (copy)",
                    short_description=original.short_description,
                    full_description=original.full_description,
                    thumbnail_url=original.thumbnail_url,
                    intro_video_url=original.intro_video_url,
                    price=original.price,
                    old_price=original.old_price,
                    is_open=False,       # safe default
                    is_active=False,     # draft
                )
                # Clone modules + lessons
                for m in original.modules.all():
                    new_m = Module.objects.create(
                        course=clone,
                        title=m.title,
                        description=m.description,
                        order=m.order,
                        is_open=m.is_open,
                        is_published=m.is_published,
                    )
                    for l in m.lessons.all():
                        Lesson.objects.create(
                            module=new_m,
                            title=l.title,
                            description=l.description,
                            order=l.order,
                            video_url=l.video_url,
                            content_html=l.content_html,
                            attachment_urls=l.attachment_urls,
                            duration_minutes=l.duration_minutes,
                            is_open=l.is_open,
                            is_preview=l.is_preview,
                        )
                messages.success(request, f'📋 Course duplicated → "{clone.title}"')
            except Course.DoesNotExist:
                messages.error(request, 'Course not found.')
            return redirect('core:admin_courses')

        # ---------- ARCHIVE / RESTORE ----------
        if action == 'toggle_archive':
            course_id = request.POST.get('course_id')
            try:
                c = Course.objects.get(pk=course_id)
                c.is_active = not c.is_active
                c.save(update_fields=['is_active'])
                state = 'restored' if c.is_active else 'archived'
                messages.success(request, f'📦 Course "{c.title}" {state}.')
            except Course.DoesNotExist:
                messages.error(request, 'Course not found.')
            return redirect('core:admin_courses')

        # ---------- CREATE / UPDATE ----------
        course_id       = (request.POST.get('course_id') or '').strip()
        title           = (request.POST.get('title') or '').strip()
        short_desc      = (request.POST.get('short_description') or '').strip()
        full_desc       = (request.POST.get('full_description') or '').strip()
        price_raw       = (request.POST.get('price') or '0').strip()
        old_price_raw   = (request.POST.get('old_price') or '').strip()
        is_open         = request.POST.get('is_open') == 'on'
        is_active       = request.POST.get('is_active') == 'on'

        # Image URL (from JS upload OR multipart fallback)
        thumbnail_url = (request.POST.get('thumbnail_url') or '').strip()
        uploaded_file = request.FILES.get('thumbnail')
        if not thumbnail_url and uploaded_file:
            try:
                result = cloudinary.uploader.upload(
                    uploaded_file,
                    folder='mourischolar/courses',
                    resource_type='image',
                )
                thumbnail_url = result.get('secure_url', '')
            except Exception as e:
                messages.error(request, f'⚠️ فشل رفع الصورة: {e}')

        # Parse numbers
        try:
            price = Decimal(price_raw or '0')
            if price < 0:
                price = Decimal('0')
        except (InvalidOperation, ValueError):
            price = Decimal('0')

        old_price = None
        if old_price_raw:
            try:
                op = Decimal(old_price_raw)
                old_price = op if op >= 0 else None
            except (InvalidOperation, ValueError):
                old_price = None

        # Validation
        if not title:
            messages.error(request, 'Course title is required.')
            return redirect('core:admin_courses')

        # Save
        try:
            if course_id:
                # ---------- UPDATE ----------
                c = Course.objects.get(pk=course_id)
                c.title = title
                c.short_description = short_desc
                c.full_description = full_desc
                c.price = price
                c.old_price = old_price
                c.is_open = is_open
                c.is_active = is_active
                if thumbnail_url:
                    c.thumbnail_url = thumbnail_url
                c.save()
                messages.success(request, f'✅ Course "{c.title}" updated.')
            else:
                # ---------- CREATE ----------
                c = Course.objects.create(
                    title=title,
                    short_description=short_desc,
                    full_description=full_desc,
                    thumbnail_url=thumbnail_url,
                    price=price,
                    old_price=old_price,
                    is_open=is_open,
                    is_active=is_active,
                )
                messages.success(request, f'✅ Course "{c.title}" created.')
        except Course.DoesNotExist:
            messages.error(request, 'Course not found.')
        except Exception as e:
            messages.error(request, f'Could not save course: {e}')

        return redirect('core:admin_courses')

    # ============================================================
    # GET — list + filters + stats
    # ============================================================
    qs = Course.objects.all().order_by('-created_at')

    search        = (request.GET.get('q') or '').strip()
    status_filter = (request.GET.get('status') or '').strip()

    if search:
        qs = qs.filter(Q(title__icontains=search) | Q(short_description__icontains=search))

    if status_filter == 'published':
        qs = qs.filter(is_active=True, is_open=True)
    elif status_filter == 'draft':
        qs = qs.filter(is_active=False)
    elif status_filter == 'closed':
        qs = qs.filter(is_active=True, is_open=False)

    # Per-course counts
    courses_data = []
    for c in qs:
        lessons_count = Lesson.objects.filter(module__course=c).count()
        students_count = CourseAccess.objects.filter(course=c, is_active=True).count()
        courses_data.append({
            'course': c,
            'lessons_count': lessons_count,
            'students_count': students_count,
        })

    # Stats
    total_courses    = Course.objects.count()
    published_count  = Course.objects.filter(is_active=True, is_open=True).count()
    draft_count      = Course.objects.filter(is_active=False).count()
    total_students   = CourseAccess.objects.filter(is_active=True).values('user').distinct().count()

    context = {
        'admin_user': request.user,
        'active_page': 'courses',
        'courses_data': courses_data,
        'total_courses': total_courses,
        'published_count': published_count,
        'draft_count': draft_count,
        'total_students': total_students,
        'search': search,
        'status_filter': status_filter,
    }
    return render(request, 'admin/courses.html', context)
# =========================================================
# ADMIN LESSONS — Real DB-powered lesson management
# =========================================================
@login_required(login_url='core:admin_login')
def admin_lessons(request, course_id):
    """
    Lesson management for a single course.
    POST actions: create / update / delete / duplicate / reorder / toggle_req
    GET: list view filtered by course
    """
    from django.shortcuts import get_object_or_404
    from django.contrib import messages
    from .models import Course, Module, Lesson

    course = get_object_or_404(Course, id=course_id)

    # ============================================================
    # POST actions
    # ============================================================
    if request.method == 'POST':
        action = (request.POST.get('action') or '').strip().lower()

        # ---------- DELETE ----------
        if action == 'delete':
            lesson_id = request.POST.get('lesson_id')
            try:
                l = Lesson.objects.get(pk=lesson_id, module__course=course)
                title = l.title
                l.delete()
                messages.success(request, f'🗑️ Lesson "{title}" deleted.')
            except Lesson.DoesNotExist:
                messages.error(request, 'Lesson not found.')
            return redirect('core:admin_lessons', course_id=course.id)

        # ---------- DUPLICATE ----------
        if action == 'duplicate':
            lesson_id = request.POST.get('lesson_id')
            try:
                original = Lesson.objects.get(pk=lesson_id, module__course=course)
                # Find max order in the same module
                max_order = (
                    Lesson.objects
                    .filter(module=original.module)
                    .order_by('-order')
                    .values_list('order', flat=True)
                    .first()
                ) or 0
                clone = Lesson.objects.create(
                    module=original.module,
                    title=f"{original.title} (copy)",
                    description=original.description,
                    order=max_order + 1,
                    video_url=original.video_url,
                    content_html=original.content_html,
                    attachment_urls=list(original.attachment_urls or []),
                    duration_minutes=original.duration_minutes,
                    is_open=False,       # safe default
                    is_preview=original.is_preview,
                )
                messages.success(request, f'📋 Lesson duplicated → "{clone.title}"')
            except Lesson.DoesNotExist:
                messages.error(request, 'Lesson not found.')
            return redirect('core:admin_lessons', course_id=course.id)

        # ---------- REORDER ----------
        if action == 'reorder':
            order_str = request.POST.get('order', '')
            try:
                ids = [int(x) for x in order_str.split(',') if x.strip().isdigit()]
            except ValueError:
                ids = []

            # Update order within the SAME module for each lesson id
            for idx, lid in enumerate(ids, start=1):
                Lesson.objects.filter(
                    id=lid, module__course=course
                ).update(order=idx)
            messages.success(request, '↕️ Lesson order updated.')
            return redirect('core:admin_lessons', course_id=course.id)

        # ---------- CREATE / UPDATE ----------
        lesson_id      = (request.POST.get('lesson_id') or '').strip()
        title          = (request.POST.get('title') or '').strip()
        description    = (request.POST.get('description') or '').strip()
        content_html   = (request.POST.get('content_html') or '').strip()
        video_url      = (request.POST.get('video_url') or '').strip()
        duration_raw   = (request.POST.get('duration_minutes') or '0').strip()
        module_id      = (request.POST.get('module_id') or '').strip()
        order_raw      = (request.POST.get('order') or '0').strip()
        is_open        = request.POST.get('is_open') == 'on'
        is_preview     = request.POST.get('is_preview') == 'on'

        # Parse ints
        try:
            duration_minutes = max(0, int(duration_raw))
        except (TypeError, ValueError):
            duration_minutes = 0

        try:
            order_val = max(1, int(order_raw))
        except (TypeError, ValueError):
            order_val = 1

        # Validation
        if not title:
            messages.error(request, 'Lesson title is required.')
            return redirect('core:admin_lessons', course_id=course.id)

        # Get or create a default module for this course
        if module_id:
            try:
                module = Module.objects.get(pk=module_id, course=course)
            except Module.DoesNotExist:
                module = None
        else:
            module = None

        if module is None:
            # Use first module, or create a default one
            module = Module.objects.filter(course=course).order_by('order').first()
            if module is None:
                module = Module.objects.create(
                    course=course,
                    title='Module 1',
                    order=1,
                    is_open=True,
                    is_published=True,
                )

        # Save
        try:
            if lesson_id:
                # ---------- UPDATE ----------
                l = Lesson.objects.get(pk=lesson_id, module__course=course)
                l.title = title
                l.description = description
                l.content_html = content_html
                l.video_url = video_url
                l.duration_minutes = duration_minutes
                l.module = module
                l.order = order_val
                l.is_open = is_open
                l.is_preview = is_preview
                l.save()
                messages.success(request, f'✅ Lesson "{l.title}" updated.')
            else:
                # ---------- CREATE ----------
                l = Lesson.objects.create(
                    module=module,
                    title=title,
                    description=description,
                    content_html=content_html,
                    video_url=video_url,
                    duration_minutes=duration_minutes,
                    order=order_val,
                    is_open=is_open,
                    is_preview=is_preview,
                )
                messages.success(request, f'✅ Lesson "{l.title}" created.')
        except Lesson.DoesNotExist:
            messages.error(request, 'Lesson not found.')
        except Exception as e:
            messages.error(request, f'Could not save lesson: {e}')

        return redirect('core:admin_lessons', course_id=course.id)

    # ============================================================
    # GET — list
    # ============================================================
    lessons_qs = (
        Lesson.objects
        .filter(module__course=course)
        .select_related('module')
        .order_by('module__order', 'order', 'id')
    )

    lessons_data = []
    for idx, l in enumerate(lessons_qs, start=1):
        lessons_data.append({
            'lesson': l,
            'display_number': idx,
            'attachments_count': len(l.attachment_urls or []),
        })

    modules_qs = Module.objects.filter(course=course).order_by('order', 'id')

    context = {
        'admin_user': request.user,
        'active_page': 'courses',
        'course': course,
        'lessons_data': lessons_data,
        'modules': modules_qs,
        'total_lessons': lessons_qs.count(),
    }
    return render(request, 'admin/lessons.html', context)
# Paste at the BOTTOM of core/views_courses.py
import json
from urllib.parse import quote

from django.db.models import Prefetch
from django.http import HttpResponseRedirect
from django.shortcuts import get_object_or_404, redirect, render
from django.urls import reverse
from django.utils.safestring import mark_safe

from .models import Course, CoursePayment, Module

WHATSAPP = '22231708835'
PAY_METHODS = {  # key: (name, account)
    'bankily': ('بنكيلي Bankily', '31708835'),
    'masrivi': ('مصرفي Masrivi', '31708835'),
    'bim': ('بيم بانك BIM', '31708835'),
    'sedad': ('سداد Sedad', '41882214'),
}


def homepage(request):
    if request.method == 'POST':  # guest order, no login needed
        course = get_object_or_404(
            Course, pk=request.POST.get('course') or 0, is_active=True, is_open=True)
        name = request.POST.get('name', '').strip()[:200]
        phone = request.POST.get('phone', '').strip()[:20]
        method = PAY_METHODS.get(request.POST.get('method'))
        if len(name) < 2 or sum(ch.isdigit() for ch in phone) < 8 or not method:
            return redirect(reverse('core:home') + '?error=1#courses')

        if course.price > 0:  # saved so you also see it in the admin panel
            CoursePayment.objects.get_or_create(
                course=course, customer_phone=phone, status='pending',
                defaults={
                    'customer_name': name,
                    'amount': course.price,
                    'admin_notes': f'طلب من الصفحة الرئيسية — {method[0]}',
                })

        message = (
            f'السلام عليكم،\n\nأرغب في الاشتراك في: {course.title}\n'
            f'المبلغ: {int(course.price):,} أوقية جديدة\n'
            f'وسيلة الدفع: {method[0]}\n\n👤 الاسم: {name}\n📞 الهاتف: {phone}\n\n'
            'سأرسل لقطة شاشة التحويل بعد قليل.')
        return HttpResponseRedirect(f'https://wa.me/{WHATSAPP}?text={quote(message)}')

    courses = list(
        Course.objects.filter(is_active=True)
        .order_by('-is_open', '-created_at')
        .prefetch_related(Prefetch(
            'modules',
            queryset=Module.objects.filter(is_published=True)
            .order_by('order', 'id').prefetch_related('lessons'),
            to_attr='published')))

    schema = {'@context': 'https://schema.org', '@graph': [
        {'@type': 'EducationalOrganization', 'name': 'Valide',
         'url': request.build_absolute_uri('/')}
    ] + [
        {'@type': 'Course', 'name': c.title,
         'description': c.short_description or c.title,
         'provider': {'@type': 'Organization', 'name': 'Valide'},
         'offers': {'@type': 'Offer', 'price': str(c.price), 'priceCurrency': 'MRU'}}
        for c in courses]}

    return render(request, 'valide_home.html', {
        'courses': courses,
        'methods': PAY_METHODS,
        'whatsapp': WHATSAPP,
        'canonical': request.build_absolute_uri(request.path),
        'schema': mark_safe(json.dumps(schema, ensure_ascii=False).replace('<', '\\u003c')),
    })
# =========================================================
# ADMIN COURSE PAYMENTS — Verify + grant access + edit/delete
# =========================================================
@login_required(login_url='core:admin_login')
def admin_course_payments(request):
    """
    Admin page: verify a student's course payment and grant access.
    - POST action=approve  → creates CoursePayment + CourseAccess
    - POST action=reject   → creates CoursePayment (status=failed)
    - POST action=edit     → updates an existing CoursePayment (+ sync access)
    - POST action=delete   → deletes a CoursePayment (+ revoke access if needed)
    - GET  ?lookup=student=... → JSON lookup (used by JS "Find Student")
    """
    from django.shortcuts import get_object_or_404
    from django.contrib import messages
    from django.http import JsonResponse
    from django.utils import timezone
    from decimal import Decimal, InvalidOperation
    from .models import (
        Course, CourseAccess, CoursePayment, User, PaymentMethod,
    )

    # ============================================================
    # GET — AJAX student lookup
    # ============================================================
    if request.method == 'GET' and request.GET.get('lookup') == 'student':
        phone_raw = (request.GET.get('phone') or '').strip()
        phone_clean = ''.join(c for c in phone_raw if c.isdigit())
        if phone_clean.startswith('222') and len(phone_clean) > 8:
            phone_clean = phone_clean[3:]

        student = (
            User.objects
            .filter(phone_number__endswith=phone_clean, role='student')
            .first()
        )

        if not student:
            return JsonResponse({'found': False})

        owned = list(
            CourseAccess.objects
            .filter(user=student, is_active=True)
            .values_list('course__title', flat=True)
        )

        return JsonResponse({
            'found': True,
            'id': student.id,
            'name': student.full_name,
            'phone': student.phone_number,
            'email': student.email or '',
            'initials': (student.first_name[:1] + (student.last_name[:1] if student.last_name else '')).upper() or 'ST',
            'owned_courses': owned,
        })

    # ============================================================
    # POST — approve / reject / edit / delete
    # ============================================================
    if request.method == 'POST':
        action = (request.POST.get('action') or '').strip().lower()

        # ---------- EDIT ----------
        if action == 'edit':
            payment_id     = request.POST.get('payment_id')
            student_id     = request.POST.get('student_id')
            course_id      = request.POST.get('course_id')
            amount_raw     = (request.POST.get('amount') or '0').strip()
            screenshot_url = (request.POST.get('screenshot_url') or '').strip()
            method_type    = (request.POST.get('method_type') or 'mauritania').strip()
            new_status     = (request.POST.get('status') or 'pending').strip().lower()

            try:
                amount = Decimal(amount_raw or '0')
                if amount < 0:
                    amount = Decimal('0')
            except (InvalidOperation, ValueError):
                amount = Decimal('0')

            try:
                payment = CoursePayment.objects.get(pk=payment_id)
                student = User.objects.get(pk=student_id, role='student')
                course  = Course.objects.get(pk=course_id)
            except (CoursePayment.DoesNotExist, User.DoesNotExist, Course.DoesNotExist):
                messages.error(request, 'Payment, student, or course not found.')
                return redirect('core:admin_course_payments')

            # Track old values for access sync
            old_status = payment.status
            old_user_id = payment.user_id
            old_course_id = payment.course_id

            # Update fields
            payment.user           = student
            payment.course         = course
            payment.customer_name  = student.full_name
            payment.customer_phone = student.phone_number
            payment.amount         = amount
            payment.method_type    = method_type
            payment.status         = new_status
            if screenshot_url:
                payment.screenshot_url = screenshot_url

            if new_status in ('confirmed', 'completed') and not payment.confirmation_date:
                payment.confirmation_date = timezone.now()

            payment.save()

            # --- Sync CourseAccess ---
            # If status became confirmed/completed → ensure access
            if new_status in ('confirmed', 'completed'):
                access, created = CourseAccess.objects.get_or_create(
                    user=student, course=course,
                    defaults={'granted_by': request.user, 'is_active': True}
                )
                if not created and not access.is_active:
                    access.is_active = True
                    access.granted_by = request.user
                    access.save(update_fields=['is_active', 'granted_by'])

            # If status moved AWAY from confirmed/completed → revoke access
            elif old_status in ('confirmed', 'completed'):
                CourseAccess.objects.filter(
                    user=student, course=course
                ).update(is_active=False)

            # If user/course changed and old pairing had access, revoke old
            if (old_user_id != student.id or old_course_id != course.id) and old_status in ('confirmed', 'completed'):
                CourseAccess.objects.filter(
                    user_id=old_user_id, course_id=old_course_id
                ).update(is_active=False)

            # Recalc course student counts (both old + new)
            for cid in {old_course_id, course.id}:
                try:
                    c = Course.objects.get(pk=cid)
                    c.total_students = CourseAccess.objects.filter(
                        course=c, is_active=True
                    ).count()
                    c.save(update_fields=['total_students'])
                except Course.DoesNotExist:
                    pass

            messages.success(request, '✅ Payment record updated.')
            return redirect('core:admin_course_payments')

        # ---------- DELETE ----------
        if action == 'delete':
            payment_id = request.POST.get('payment_id')
            try:
                payment = CoursePayment.objects.get(pk=payment_id)
            except CoursePayment.DoesNotExist:
                messages.error(request, 'Payment not found.')
                return redirect('core:admin_course_payments')

            # Revoke access if this payment granted it
            if payment.status in ('confirmed', 'completed') and payment.user_id and payment.course_id:
                CourseAccess.objects.filter(
                    user_id=payment.user_id, course_id=payment.course_id
                ).update(is_active=False)
                # Recalc count
                try:
                    c = Course.objects.get(pk=payment.course_id)
                    c.total_students = CourseAccess.objects.filter(
                        course=c, is_active=True
                    ).count()
                    c.save(update_fields=['total_students'])
                except Course.DoesNotExist:
                    pass

            name = payment.customer_name or 'student'
            payment.delete()
            messages.success(request, f'🗑️ Payment for {name} deleted.')
            return redirect('core:admin_course_payments')

        # ---------- APPROVE / REJECT (existing flow) ----------
        student_id     = request.POST.get('student_id')
        course_id      = request.POST.get('course_id')
        amount_raw     = (request.POST.get('amount') or '0').strip()
        screenshot_url = (request.POST.get('screenshot_url') or '').strip()
        method_type    = (request.POST.get('method_type') or 'mauritania').strip()

        try:
            amount = Decimal(amount_raw or '0')
            if amount < 0:
                amount = Decimal('0')
        except (InvalidOperation, ValueError):
            amount = Decimal('0')

        if not student_id or not course_id:
            messages.error(request, 'Missing student or course.')
            return redirect('core:admin_course_payments')

        try:
            student = User.objects.get(pk=student_id, role='student')
            course  = Course.objects.get(pk=course_id)
        except (User.DoesNotExist, Course.DoesNotExist):
            messages.error(request, 'Student or course not found.')
            return redirect('core:admin_course_payments')

        payment = CoursePayment.objects.create(
            course=course,
            user=student,
            customer_name=student.full_name,
            customer_phone=student.phone_number,
            customer_country=getattr(student, 'country', '') or '',
            method_type=method_type,
            amount=amount,
            screenshot_url=screenshot_url,
            status='pending',
            admin_notes='',
        )

        if action == 'approve':
            payment.status = 'confirmed'
            payment.confirmation_date = timezone.now()
            payment.save(update_fields=['status', 'confirmation_date'])

            access, created = CourseAccess.objects.get_or_create(
                user=student, course=course,
                defaults={'granted_by': request.user, 'is_active': True}
            )
            if not created and not access.is_active:
                access.is_active = True
                access.granted_by = request.user
                access.save(update_fields=['is_active', 'granted_by'])

            course.total_students = CourseAccess.objects.filter(
                course=course, is_active=True
            ).count()
            course.save(update_fields=['total_students'])

            messages.success(
                request,
                f'✅ Access granted to {student.full_name} for "{course.title}".'
            )

        elif action == 'reject':
            payment.status = 'failed'
            payment.save(update_fields=['status'])
            messages.warning(
                request,
                f'⚠️ Payment rejected for {student.full_name} — "{course.title}".'
            )
        else:
            messages.error(request, 'Unknown action.')

        return redirect('core:admin_course_payments')

    # ============================================================
    # GET — render page
    # ============================================================
    courses = Course.objects.filter(is_active=True).order_by('title')

    recent = (
        CoursePayment.objects
        .select_related('course', 'user')
        .order_by('-order_date')[:20]
    )

    recent_data = []
    for p in recent:
        recent_data.append({
            'payment': p,
            'student_name': p.customer_name or (p.user.full_name if p.user else '—'),
            'initials': (
                (p.customer_name[:1] if p.customer_name else '') +
                (p.customer_name.split()[-1][:1] if p.customer_name and len(p.customer_name.split()) > 1 else '')
            ).upper() or 'ST',
            'course_title': p.course.title if p.course else '—',
            'student_id': p.user_id or '',
            'course_id': p.course_id or '',
            'student_phone': p.customer_phone or '',
        })

    context = {
        'admin_user': request.user,
        'active_page': 'course_payments',
        'courses': courses,
        'recent_payments': recent_data,
    }
    return render(request, 'admin/course_payments.html', context)
# =========================================================
# ADMIN USERS — User management (students + admins)
# =========================================================
@login_required(login_url='core:admin_login')
def admin_users(request):
    """
    User management — list, filter, search, create, edit, delete.
    POST actions: create / update / delete / toggle_active / toggle_role
    GET: list view with filters
    """
    from django.contrib import messages
    from django.contrib.auth import get_user_model
    from django.db.models import Q
    from .models import CourseAccess, CoursePayment, LessonProgress, QuizAttempt, Payment

    User = get_user_model()

    # ============================================================
    # POST — actions
    # ============================================================
    if request.method == 'POST':
        action = (request.POST.get('action') or '').strip().lower()
        user_id = request.POST.get('user_id')

        # ---------- DELETE ----------
        if action == 'delete':
            try:
                u = User.objects.get(pk=user_id)
                # Prevent deleting yourself
                if u.id == request.user.id:
                    messages.error(request, 'You cannot delete your own account.')
                    return redirect('core:admin_users')
                name = u.full_name
                u.delete()
                messages.success(request, f'🗑️ User "{name}" deleted.')
            except User.DoesNotExist:
                messages.error(request, 'User not found.')
            return redirect('core:admin_users')

        # ---------- TOGGLE ACTIVE ----------
        if action == 'toggle_active':
            try:
                u = User.objects.get(pk=user_id)
                if u.id == request.user.id:
                    messages.error(request, 'You cannot deactivate your own account.')
                    return redirect('core:admin_users')
                u.is_active = not u.is_active
                u.save(update_fields=['is_active'])
                state = 'activated' if u.is_active else 'deactivated'
                messages.success(request, f'User "{u.full_name}" {state}.')
            except User.DoesNotExist:
                messages.error(request, 'User not found.')
            return redirect('core:admin_users')

        # ---------- TOGGLE ROLE ----------
        if action == 'toggle_role':
            try:
                u = User.objects.get(pk=user_id)
                if u.id == request.user.id:
                    messages.error(request, 'You cannot change your own role.')
                    return redirect('core:admin_users')
                u.role = 'admin' if u.role == 'student' else 'student'
                u.is_staff = (u.role == 'admin')
                u.save(update_fields=['role', 'is_staff'])
                messages.success(request, f'Role changed to "{u.role}" for {u.full_name}.')
            except User.DoesNotExist:
                messages.error(request, 'User not found.')
            return redirect('core:admin_users')

        # ---------- CREATE / UPDATE ----------
        full_name    = (request.POST.get('full_name') or '').strip()
        phone_number = (request.POST.get('phone_number') or '').strip()
        email        = (request.POST.get('email') or '').strip()
        password     = (request.POST.get('password') or '').strip()
        role         = (request.POST.get('role') or 'student').strip().lower()
        is_active    = request.POST.get('is_active') == 'on'
        is_staff     = request.POST.get('is_staff') == 'on'

        if not full_name:
            messages.error(request, 'Full name is required.')
            return redirect('core:admin_users')
        if not phone_number:
            messages.error(request, 'Phone number is required.')
            return redirect('core:admin_users')

        if role not in ('student', 'admin'):
            role = 'student'

        # Split full name into first/last
        parts = full_name.split(' ', 1)
        first_name = parts[0]
        last_name = parts[1] if len(parts) > 1 else ''

        try:
            if user_id:
                # ---------- UPDATE ----------
                u = User.objects.get(pk=user_id)

                # Check phone uniqueness (excluding self)
                if User.objects.filter(phone_number=phone_number).exclude(pk=u.pk).exists():
                    messages.error(request, 'This phone number is already used by another user.')
                    return redirect('core:admin_users')

                u.first_name = first_name
                u.last_name = last_name
                u.phone_number = phone_number
                u.email = email
                u.role = role
                u.is_active = is_active
                u.is_staff = is_staff or (role == 'admin')

                if password:
                    u.set_password(password)

                u.save()
                messages.success(request, f'✅ User "{u.full_name}" updated.')

            else:
                # ---------- CREATE ----------
                if User.objects.filter(phone_number=phone_number).exists():
                    messages.error(request, 'This phone number is already registered.')
                    return redirect('core:admin_users')
                if User.objects.filter(username=phone_number).exists():
                    messages.error(request, 'This username is already taken.')
                    return redirect('core:admin_users')
                if not password:
                    messages.error(request, 'Password is required for new users.')
                    return redirect('core:admin_users')

                u = User.objects.create_user(
                    username=phone_number,
                    password=password,
                    phone_number=phone_number,
                    first_name=first_name,
                    last_name=last_name,
                    email=email,
                    role=role,
                )
                u.is_active = is_active
                u.is_staff = is_staff or (role == 'admin')
                u.save()
                messages.success(request, f'✅ User "{u.full_name}" created.')

        except User.DoesNotExist:
            messages.error(request, 'User not found.')
        except Exception as e:
            messages.error(request, f'Could not save user: {e}')

        return redirect('core:admin_users')

    # ============================================================
    # GET — list + filters + stats
    # ============================================================
    qs = User.objects.all().order_by('-date_joined')

    search = (request.GET.get('q') or '').strip()
    role_filter = (request.GET.get('role') or '').strip()
    status_filter = (request.GET.get('status') or '').strip()

    if search:
        qs = qs.filter(
            Q(first_name__icontains=search) |
            Q(last_name__icontains=search) |
            Q(phone_number__icontains=search) |
            Q(email__icontains=search) |
            Q(username__icontains=search)
        )
    if role_filter in ('student', 'admin'):
        qs = qs.filter(role=role_filter)
    if status_filter == 'active':
        qs = qs.filter(is_active=True)
    elif status_filter == 'inactive':
        qs = qs.filter(is_active=False)

    # Per-user enrich (course count, payments count)
    users_data = []
    for u in qs[:200]:
        courses_count = CourseAccess.objects.filter(user=u, is_active=True).count()
        users_data.append({
            'user': u,
            'courses_count': courses_count,
            'initials': (
                (u.first_name[:1] if u.first_name else '') +
                (u.last_name[:1] if u.last_name else '')
            ).upper() or (u.username[:2].upper() if u.username else 'U'),
        })

    # Stats
    total_users = User.objects.count()
    total_students = User.objects.filter(role='student').count()
    total_admins = User.objects.filter(role='admin').count()
    active_count = User.objects.filter(is_active=True).count()
    inactive_count = total_users - active_count

    context = {
        'admin_user': request.user,
        'active_page': 'users',
        'users_data': users_data,
        'total_users': total_users,
        'total_students': total_students,
        'total_admins': total_admins,
        'active_count': active_count,
        'inactive_count': inactive_count,
        'search': search,
        'role_filter': role_filter,
        'status_filter': status_filter,
    }
    return render(request, 'admin/users.html', context)


@login_required(login_url='core:admin_login')
def admin_user_detail(request, user_id):
    """
    Detailed view of a single user — their courses, payments, progress, quiz attempts.
    """
    from django.shortcuts import get_object_or_404
    from django.contrib.auth import get_user_model
    from .models import (
        CourseAccess, CoursePayment, LessonProgress, QuizAttempt, Payment,
    )

    User = get_user_model()
    user = get_object_or_404(User, pk=user_id)

    # Course accesses
    course_accesses = (
        CourseAccess.objects
        .filter(user=user)
        .select_related('course')
        .order_by('-granted_at')
    )

    # Course payments
    course_payments = (
        CoursePayment.objects
        .filter(user=user)
        .select_related('course')
        .order_by('-order_date')[:20]
    )

    # Lesson progress (completed lessons)
    lesson_progress = (
        LessonProgress.objects
        .filter(user=user, is_completed=True)
        .select_related('lesson', 'lesson__module', 'lesson__module__course')
        .order_by('-last_viewed_at')[:20]
    )

    # Quiz attempts
    quiz_attempts = (
        QuizAttempt.objects
        .filter(user=user)
        .select_related('quiz', 'quiz__lesson')
        .order_by('-started_at')[:10]
    )

    context = {
        'admin_user': request.user,
        'active_page': 'users',
        'profile_user': user,
        'initials': (
            (user.first_name[:1] if user.first_name else '') +
            (user.last_name[:1] if user.last_name else '')
        ).upper() or (user.username[:2].upper() if user.username else 'U'),
        'course_accesses': course_accesses,
        'course_payments': course_payments,
        'lesson_progress': lesson_progress,
        'quiz_attempts': quiz_attempts,
        'total_courses': course_accesses.filter(is_active=True).count(),
        'total_completed_lessons': LessonProgress.objects.filter(user=user, is_completed=True).count(),
        'total_quiz_attempts': QuizAttempt.objects.filter(user=user).count(),
    }
    return render(request, 'admin/user_detail.html', context)
# =========================================================
# VALIDE LANDING — Algorithmes + Architecture (200 MRU)
# =========================================================
from django.shortcuts import render
from django.db.models import Prefetch
from .models import Course, Module

# =========================================================
# VALIDE LANDING — Algorithmes + Architecture (200 MRU)
# =========================================================
from django.shortcuts import render
from django.db.models import Prefetch
from .models import Course, Module

# =========================================================
# VALIDE LANDING — CV Algorithmes + CV Architecture (200 MRU)
# =========================================================
from django.shortcuts import render
from django.db.models import Prefetch
from .models import Course, Module

def valide_landing(request):
    """
    صفحة هبوط مستقلة: كورسان (Algorithmes + Architecture) بسعر 200 MRU ثابت.
    - هديتان مجانيتان: CV Algorithmes + CV Architecture.
    - السعر ثابت في الكود (200) — لا يعتمد على price من DB.
    """
    TARGET_SLUGS = ['algorithmes', 'architecture-des-ordinateurs', 'algorithme', 'architecture']

    courses = list(
        Course.objects.filter(is_active=True)
        .prefetch_related(
            Prefetch(
                'modules',
                queryset=Module.objects.filter(is_published=True)
                .order_by('order', 'id')
                .prefetch_related('lessons'),
                to_attr='published_modules',
            )
        )
        .order_by('-is_open', '-created_at')
    )

    target = [
        c for c in courses
        if c.slug in TARGET_SLUGS
        or 'algorithm' in (c.slug or '').lower()
        or 'architecture' in (c.slug or '').lower()
    ]

    if not target:
        target = courses[:2]

    if len(target) < 2 and len(courses) >= 2:
        for c in courses:
            if c not in target:
                target.append(c)
            if len(target) >= 2:
                break

    payment_methods = [
        {'slug': 'bankily', 'name': 'بنكيلي / Bankily', 'account': '31708835', 'icon': '🏦'},
        {'slug': 'masrivi', 'name': 'مصرفي / Masrivi',  'account': '31708835', 'icon': '💳'},
        {'slug': 'bim',     'name': 'بيم بانك / BIM',   'account': '31708835', 'icon': '🏛️'},
        {'slug': 'sedad',   'name': 'سداد / Sedad',     'account': '41882214', 'icon': '💰'},
    ]

    return render(request, 'features/valide_landing.html', {
        'courses': target,
        # 🎁 هدية 1: CV Algorithmes
        'cv_url':          'https://drive.google.com/file/d/1ymxLHipL2ghXJj58NKwF-4msTmn_4NtO/view?usp=sharing',
        'cv_download_url': 'https://drive.google.com/uc?export=download&id=1ymxLHipL2ghXJj58NKwF-4msTmn_4NtO',
        # 🎁 هدية 2: CV Architecture des Ordinateurs
        'arch_url':          'https://drive.google.com/file/d/12tqYtyamXl6jhLKjATB4tmeZYVtmWk6m/view?usp=sharing',
        'arch_download_url': 'https://drive.google.com/uc?export=download&id=12tqYtyamXl6jhLKjATB4tmeZYVtmWk6m',
        # 💰 سعر ثابت (موش من DB)
        'price': 200,
        'old_price': 700,
        'whatsapp': '22231708835',
        'payment_methods': payment_methods,
    })