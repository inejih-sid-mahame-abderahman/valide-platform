# core/views_courses.py
from django.shortcuts import render, get_object_or_404, redirect
from django.contrib.auth.decorators import login_required
from django.contrib import messages
from django.utils import timezone
from django.http import JsonResponse
from .models import (
    Course, Module, Lesson, CourseAccess, LessonProgress, 
    LessonQuiz, QuizQuestion, QuizAttempt, QuizAnswer
)
"""
Views خاصة بالكورسات والطلاب — ملف منفصل عن views.py
"""
from django.shortcuts import render, redirect
from django.contrib.auth import login, get_user_model
from django.contrib import messages
from django.views.decorators.http import require_http_methods
from django.contrib.auth.decorators import login_required
from django.contrib import messages
User = get_user_model()


@require_http_methods(["GET", "POST"])
def student_signup(request):
    """
    تسجيل طالب جديد — بالهاتف فقط.
    - username = phone_number
    - role = 'student'
    """
    if request.user.is_authenticated:
        return redirect('core:student_dashboard')

    form_data = {
        'full_name': '',
        'phone_number': '',
    }
    error_message = None

    if request.method == 'POST':
        full_name     = (request.POST.get('full_name') or '').strip()
        phone_number  = (request.POST.get('phone_number') or '').strip()
        password      = request.POST.get('password') or ''
        confirm_pass  = request.POST.get('confirm_password') or ''

        form_data['full_name']    = full_name
        form_data['phone_number'] = phone_number

        errors = []

        if len(full_name) < 2:
            errors.append('الرجاء إدخال اسمك الكامل (حرفين على الأقل).')

        phone_clean = ''.join(c for c in phone_number if c.isdigit())
        if len(phone_clean) < 8 or len(phone_clean) > 15:
            errors.append('الرجاء إدخال رقم هاتف صحيح.')

        if User.objects.filter(phone_number=phone_number).exists() or \
           User.objects.filter(username=phone_number).exists():
            errors.append('هذا الرقم مسجل من قبل. جرّب الدخول بدلاً من ذلك.')

        if len(password) < 6:
            errors.append('كلمة المرور يجب أن تكون 6 أحرف على الأقل.')

        if password != confirm_pass:
            errors.append('كلمتا المرور غير متطابقتين.')

        if errors:
            error_message = errors[0]
        else:
            try:
                user = User.objects.create_user(
                    username      = phone_number,
                    password      = password,
                    phone_number  = phone_number,
                    first_name    = full_name,
                    role          = 'student',
                )
                login(request, user)
                messages.success(request, '✅ تم إنشاء حسابك بنجاح. أهلاً بك!')
                return redirect('core:student_dashboard')
            except Exception as e:
                error_message = f'حدث خطأ غير متوقع: {e}'

    return render(request, 'studentcourse/signup.html', {
        'form_data':     form_data,
        'error_message': error_message,
    })
from django.contrib.auth import authenticate, logout as auth_logout


@require_http_methods(["GET", "POST"])
def student_login(request):
    """
    تسجيل دخول الطالب — بالهاتف فقط.
    """
    if request.user.is_authenticated:
        return redirect('core:student_dashboard')

    form_data = {'phone_number': ''}
    error_message = None

    if request.method == 'POST':
        phone_number = (request.POST.get('phone_number') or '').strip()
        password     = request.POST.get('password') or ''

        form_data['phone_number'] = phone_number

        if not phone_number or not password:
            error_message = 'الرجاء إدخال رقم الهاتف وكلمة المرور.'
        else:
            user = authenticate(request, username=phone_number, password=password)

            if user is None:
                try:
                    u = User.objects.get(phone_number=phone_number)
                    user = authenticate(request, username=u.username, password=password)
                except User.DoesNotExist:
                    user = None

            if user is not None:
                if user.role == 'student':
                    login(request, user)
                    messages.success(request, f'✅ أهلاً بك مجددًا!')

                    return redirect('core:student_dashboard')
                else:
                    error_message = 'هذا الحساب ليس حساب طالب.'
            else:
                error_message = 'رقم الهاتف أو كلمة المرور غير صحيحة.'

    return render(request, 'studentcourse/login.html', {
        'form_data':     form_data,
        'error_message': error_message,
    })


def student_logout(request):
    """تسجيل خروج الطالب."""
    auth_logout(request)
    return redirect('core:student_login')


from django.utils import timezone


@login_required(login_url='core:student_login')
def student_dashboard(request):
    """
    لوحة الطالب الرئيسية — كل شيء ديناميكي من الـ DB.
    """
    from .models import (
        CourseAccess, Lesson, LessonProgress, Course,
        LessonQuiz, QuizAttempt,
    )

    user = request.user

    access_qs = CourseAccess.objects.filter(
        user=user, is_active=True,
        course__is_active=True,
    ).select_related('course').order_by('-granted_at')

    courses_data = []
    total_completed_lessons = 0
    total_lessons_all = 0
    total_completed_courses = 0

    owned_course_ids = []

    for access in access_qs:
        course = access.course
        owned_course_ids.append(course.id)

        total_lessons = Lesson.objects.filter(
            module__course=course,
        ).count()

        # ✅ FIX: is_completed OR quiz_passed (بدل AND)
        completed_count = LessonProgress.objects.filter(
            user=user, lesson__module__course=course,
        ).filter(
            models_Q_completed_or_passed()
        ).count()

        if total_lessons > 0:
            percentage = int((completed_count / total_lessons) * 100)
        else:
            percentage = 0

        # ✅ FIX: next_lesson — نستثني فقط المكتمل فعلياً (OR)
        next_lesson = (
            Lesson.objects
            .filter(module__course=course, is_open=True)
            .exclude(
                progress_records__user=user,
            )
            .exclude(
                progress_records__user=user,
                progress_records__is_completed=True,
            )
            .order_by('module__order', 'order')
            .first()
        )

        if percentage >= 100:
            status = 'completed'
            status_label = 'مكتملة'
        elif completed_count == 0:
            status = 'not_started'
            status_label = 'لم تبدأ بعد'
        else:
            status = 'in_progress'
            status_label = 'جارية'

        courses_data.append({
            'course': course,
            'percentage': percentage,
            'status': status,
            'status_label': status_label,
            'total_lessons': total_lessons,
            'completed_lessons': completed_count,
            'next_lesson': next_lesson,
        })

        total_completed_lessons += completed_count
        total_lessons_all += total_lessons
        if percentage >= 100:
            total_completed_courses += 1

    total_courses = len(courses_data)

    if total_lessons_all > 0:
        overall_progress = int((total_completed_lessons / total_lessons_all) * 100)
    else:
        overall_progress = 0

    current_course_data = None
    for c in courses_data:
        if c['status'] == 'in_progress':
            current_course_data = c
            break

    if not current_course_data and courses_data:
        current_course_data = courses_data[0]

    recent_activity = (
        LessonProgress.objects
        .filter(user=user)
        .select_related('lesson', 'lesson__module', 'lesson__module__course')
        .order_by('-last_viewed_at')[:4]
    )

    available_qs = (
        Course.objects
        .filter(is_active=True, is_open=True)
        .exclude(id__in=owned_course_ids)
        .order_by('-created_at')
    )

    available_courses = []
    for course in available_qs:
        available_courses.append({
            'course': course,
            'total_lessons': course.total_lessons,
            'total_modules': course.total_modules,
        })

    # ============================================================
    # ✅ NEW: student_resources — من Lesson.attachment_urls (روابط DB)
    # ============================================================
    student_resources = []
    lessons_with_attachments = (
        Lesson.objects
        .filter(module__course_id__in=owned_course_ids)
        .exclude(attachment_urls=[])
        .exclude(attachment_urls__isnull=True)
        .select_related('module', 'module__course')
        .order_by('-created_at')
    )

    for lesson in lessons_with_attachments:
        for att_url in (lesson.attachment_urls or []):
            if not att_url:
                continue
            url_lower = att_url.lower().split('?')[0]
            if url_lower.endswith('.pdf'):
                ext, icon, icon_bg = 'PDF', 'description', 'bg-[#0f172a]'
            elif url_lower.endswith(('.doc', '.docx')):
                ext, icon, icon_bg = 'DOCX', 'article', 'bg-[#16A34A]'
            elif url_lower.endswith(('.xls', '.xlsx')):
                ext, icon, icon_bg = 'XLSX', 'table_chart', 'bg-[#15803d]'
            elif url_lower.endswith(('.ppt', '.pptx')):
                ext, icon, icon_bg = 'PPTX', 'slideshow', 'bg-[#F97316]'
            else:
                ext, icon, icon_bg = 'FILE', 'insert_drive_file', 'bg-[#475569]'

            file_name = att_url.split('/')[-1] or f"{lesson.title}.{ext.lower()}"
            student_resources.append({
                'title': lesson.title,
                'subtitle': f"{ext} · {lesson.module.course.title}",
                'url': att_url,
                'file_name': file_name,
                'ext': ext,
                'icon': icon,
                'icon_bg': icon_bg,
            })

    student_resources = student_resources[:5]

    # ============================================================
    # ✅ NEW: student_quizzes — من LessonQuiz المرتبطة بدروس الطالب
    # ============================================================
    student_quizzes = []
    quizzes_qs = (
        LessonQuiz.objects
        .filter(
            lesson__module__course_id__in=owned_course_ids,
            is_active=True,
        )
        .select_related('lesson', 'lesson__module', 'lesson__module__course')
        .order_by('-created_at')
    )

    for quiz in quizzes_qs:
        # آخر محاولة لهذا الطالب على هذا الاختبار
        latest_attempt = (
            QuizAttempt.objects
            .filter(user=user, quiz=quiz)
            .order_by('-started_at')
            .first()
        )

        if latest_attempt is None:
            quiz_status = 'not_attempted'
            quiz_status_label = 'لم يُؤدَّ بعد'
            quiz_status_class = 'text-on-surface-variant'
            quiz_score = None
            quiz_btn_label = 'ابدأ'
            quiz_btn_class = 'bg-[#0f172a] text-white hover:bg-[#1e293b]'
        elif latest_attempt.passed:
            quiz_status = 'passed'
            quiz_status_label = f"✓ نجحت — {latest_attempt.score_percentage}%"
            quiz_status_class = 'text-[#16A34A] font-semibold'
            quiz_score = latest_attempt.score_percentage
            quiz_btn_label = 'عرض'
            quiz_btn_class = 'bg-surface-container-high text-on-surface hover:bg-surface-container-highest'
        else:
            quiz_status = 'failed'
            quiz_status_label = f"✗ لم تنجح — {latest_attempt.score_percentage}%"
            quiz_status_class = 'text-red-600 font-semibold'
            quiz_score = latest_attempt.score_percentage
            quiz_btn_label = 'أعد المحاولة'
            quiz_btn_class = 'bg-[#0f172a] text-white hover:bg-[#1e293b]'

        student_quizzes.append({
            'quiz': quiz,
            'lesson': quiz.lesson,
            'course': quiz.lesson.module.course,
            'status': quiz_status,
            'status_label': quiz_status_label,
            'status_class': quiz_status_class,
            'score': quiz_score,
            'btn_label': quiz_btn_label,
            'btn_class': quiz_btn_class,
            'take_url_name': 'core:student_quiz_take',
            'result_url_name': 'core:student_quiz_result',
            'latest_attempt_id': latest_attempt.id if latest_attempt else None,
        })

    student_quizzes = student_quizzes[:5]

    today = timezone.now()

    context = {
        'user': user,
        'courses_data': courses_data,
        'available_courses': available_courses,
        'total_courses': total_courses,
        'available_count': len(available_courses),
        'completed_courses': total_completed_courses,
        'total_completed_lessons': total_completed_lessons,
        'overall_progress': overall_progress,
        'current_course_data': current_course_data,
        'recent_activity': recent_activity,
        'student_resources': student_resources,
        'student_quizzes': student_quizzes,
        'today': today,
    }
    return render(request, 'studentcourse/dashboard.html', context)

@login_required(login_url='core:student_login')
def student_courses(request):
    """
    صفحة قائمة الكورسات — كل شيء ديناميكي من الـ DB.
    """
    from .models import Course, CourseAccess

    user = request.user

    all_courses = (
        Course.objects
        .filter(is_active=True)
        .prefetch_related('modules__lessons')
        .order_by('-is_open', '-created_at')
    )

    owned_course_ids = set(
        CourseAccess.objects
        .filter(user=user, is_active=True)
        .values_list('course_id', flat=True)
    )

    courses_data = []
    for course in all_courses:
        total_lessons = course.total_lessons
        total_modules = course.total_modules
        has_access = course.id in owned_course_ids

        percentage = 0
        if has_access and total_lessons > 0:
            from .models import LessonProgress
            # ✅ FIX: is_completed OR quiz_passed
            completed = LessonProgress.objects.filter(
                user=user,
                lesson__module__course=course,
            ).filter(
                models_Q_completed_or_passed()
            ).count()
            percentage = int((completed / total_lessons) * 100)

        courses_data.append({
            'course': course,
            'total_lessons': total_lessons,
            'total_modules': total_modules,
            'has_access': has_access,
            'percentage': percentage,
        })

    context = {
        'user': user,
        'courses_data': courses_data,
        'total_courses': len(courses_data),
        'owned_count': len(owned_course_ids),
    }
    return render(request, 'studentcourse/courses.html', context)


@login_required(login_url='core:student_login')
def student_course_detail(request, slug):
    """
    صفحة تفاصيل الكورس — حالتان حسب وصول الطالب.
    """
    from django.shortcuts import get_object_or_404
    from .models import (
        Course, Module, Lesson, CourseAccess, LessonProgress,
    )

    user = request.user
    course = get_object_or_404(Course, slug=slug, is_active=True)

    has_access = CourseAccess.objects.filter(
        user=user, course=course, is_active=True,
    ).exists()

    modules_qs = (
        Module.objects
        .filter(course=course, is_published=True)
        .prefetch_related('lessons')
        .order_by('order', 'id')
    )

    curriculum = []
    total_lessons = 0

    for module in modules_qs:
        lessons_list = []
        for lesson in module.lessons.all().order_by('order', 'id'):
            total_lessons += 1
            lessons_list.append({
                'lesson': lesson,
                'is_accessible': lesson.is_preview or (has_access and lesson.is_open),
                'is_preview': lesson.is_preview,
                'is_open': lesson.is_open,
            })
        curriculum.append({
            'module': module,
            'lessons': lessons_list,
            'total_lessons': len(lessons_list),
        })

    percentage = 0
    completed_lessons = 0
    next_lesson = None
    if has_access and total_lessons > 0:
        # ✅ FIX: is_completed OR quiz_passed
        completed_lessons = LessonProgress.objects.filter(
            user=user,
            lesson__module__course=course,
        ).filter(
            models_Q_completed_or_passed()
        ).count()
        percentage = int((completed_lessons / total_lessons) * 100)

        next_lesson = (
            Lesson.objects
            .filter(module__course=course, is_open=True)
            .exclude(
                progress_records__user=user,
            )
            .exclude(
                progress_records__user=user,
                progress_records__is_completed=True,
            )
            .order_by('module__order', 'order')
            .first()
        )

    context = {
        'user': user,
        'course': course,
        'has_access': has_access,
        'curriculum': curriculum,
        'total_lessons': total_lessons,
        'total_modules': course.total_modules,
        'percentage': percentage,
        'completed_lessons': completed_lessons,
        'next_lesson': next_lesson,
        'whatsapp_number': '22231708835',
    }
    return render(request, 'studentcourse/course_details.html', context)


@login_required(login_url='core:student_login')
def student_course_payment(request, slug):
    """
    صفحة الدفع للكورسات — يفتحها الطالب من صفحة تفاصيل الكورس.
    """
    from django.shortcuts import get_object_or_404
    from .models import Course, CourseAccess

    user = request.user
    course = get_object_or_404(Course, slug=slug, is_active=True)

    if CourseAccess.objects.filter(
        user=user, course=course, is_active=True,
    ).exists():
        messages.info(request, 'أنت مشترك في هذه الدورة بالفعل.')
        return redirect('core:student_course_detail', slug=course.slug)

    if not course.is_open:
        messages.error(request, 'التسجيل في هذه الدورة مغلق حاليًا.')
        return redirect('core:student_course_detail', slug=course.slug)

    payment_methods = [
        {
            'key': 'bankily',
            'name': 'بنكيلي',
            'name_en': 'Bankily',
            'account': '31708835',
            'logo': 'https://res.cloudinary.com/dobbzalqp/image/upload/v1784469744/rdhnjzqxyp4qmqsm40ck.png',
            'color': '#F97316',
        },
        {
            'key': 'masrivi',
            'name': 'مصرفي',
            'name_en': 'Masrivi',
            'account': '31708835',
            'logo': 'https://res.cloudinary.com/dobbzalqp/image/upload/v1784469739/wftfghzhkm16ndfcpuud.avif',
            'color': '#0EA5E9',
        },
        {
            'key': 'bim',
            'name': 'بيم بانك',
            'name_en': 'BIM Bank',
            'account': '31708835',
            'logo': 'https://res.cloudinary.com/dobbzalqp/image/upload/v1784469733/ay8ln66pk15asfkvp28h.jpg',
            'color': '#1D4ED8',
        },
        {
            'key': 'sedad',
            'name': 'سداد',
            'name_en': 'Sedad',
            'account': '41882214',
            'logo': 'https://res.cloudinary.com/dobbzalqp/image/upload/v1789464497/yau8yruich0sebr18qax.jpg',
            'color': '#16A34A',
        },
    ]

    student_name = user.first_name or user.phone_number or user.username
    student_phone = user.phone_number or ''
    amount = int(course.price or 0)

    whatsapp_base = (
        f"السلام عليكم،\n\n"
        f"أرغب في الاشتراك في: {course.title}\n"
        f"المبلغ: {amount:,} أوقية جديدة\n\n"
        f"👤 الاسم: {student_name}\n"
        f"📞 الهاتف: {student_phone}\n\n"
        f"سأرسل لقطة شاشة التحويل بعد قليل."
    )

    context = {
        'user': user,
        'course': course,
        'payment_methods': payment_methods,
        'amount': amount,
        'student_name': student_name,
        'student_phone': student_phone,
        'whatsapp_number': '22231708835',
        'whatsapp_base_message': whatsapp_base,
    }
    return render(request, 'studentcourse/course_payment.html', context)


# ✅ FIX HELPER: شرط موحد لـ "الدرس مكتمل" = is_completed OR quiz_passed
def models_Q_completed_or_passed():
    from django.db.models import Q
    return Q(is_completed=True) | Q(quiz_passed=True)


@login_required(login_url='core:student_login')
def student_course_learn(request, slug):
    """
    صفحة المنهاج الكامل (كل الدروس) — بعد ما يفتح الطالب الكورس.
    """
    from django.shortcuts import get_object_or_404
    from .models import (
        Course, Module, Lesson, CourseAccess, LessonProgress,
    )

    user = request.user
    course = get_object_or_404(Course, slug=slug, is_active=True)

    has_access = CourseAccess.objects.filter(
        user=user, course=course, is_active=True,
    ).exists()

    if not has_access:
        messages.error(request, 'يجب الاشتراك في الدورة للوصول إلى الدروس.')
        return redirect('core:student_course_detail', slug=course.slug)

    modules_qs = (
        Module.objects
        .filter(course=course, is_published=True)
        .prefetch_related('lessons')
        .order_by('order', 'id')
    )

    progress_map = {
        p.lesson_id: p
        for p in LessonProgress.objects.filter(
            user=user,
            lesson__module__course=course,
        )
    }

    all_lessons_ordered = []
    for module in modules_qs:
        for lesson in module.lessons.all().order_by('order', 'id'):
            all_lessons_ordered.append(lesson)

    lesson_allowed = {}
    previous_completed = True

    for lesson in all_lessons_ordered:
        is_open = bool(lesson.is_open)
        allowed = is_open and previous_completed
        lesson_allowed[lesson.id] = allowed

        prog = progress_map.get(lesson.id)
        # ✅ FIX: is_completed OR quiz_passed
        this_completed = bool(prog and (prog.is_completed or prog.quiz_passed))
        previous_completed = this_completed

    current_lesson_id = None
    for lesson in all_lessons_ordered:
        if not lesson_allowed.get(lesson.id):
            continue
        prog = progress_map.get(lesson.id)
        # ✅ FIX: is_completed OR quiz_passed
        completed = bool(prog and (prog.is_completed or prog.quiz_passed))
        if not completed:
            current_lesson_id = lesson.id
            break

    if current_lesson_id is None and all_lessons_ordered:
        current_lesson_id = all_lessons_ordered[-1].id

    curriculum = []
    for module in modules_qs:
        lessons_view = []
        completed_in_module = 0
        total_in_module = 0

        for lesson in module.lessons.all().order_by('order', 'id'):
            total_in_module += 1
            prog = progress_map.get(lesson.id)
            # ✅ FIX: is_completed OR quiz_passed
            is_completed = bool(prog and (prog.is_completed or prog.quiz_passed))
            is_current = (lesson.id == current_lesson_id)

            if is_completed:
                completed_in_module += 1

            lessons_view.append({
                'lesson': lesson,
                'is_completed': is_completed,
                'is_current': is_current,
                'is_allowed': lesson_allowed.get(lesson.id, False),
                'duration': lesson.duration_minutes or 0,
            })

        module_pct = int((completed_in_module / total_in_module) * 100) if total_in_module else 0

        curriculum.append({
            'module': module,
            'lessons': lessons_view,
            'total_lessons': total_in_module,
            'completed_lessons': completed_in_module,
            'percentage': module_pct,
            'is_completed': (module_pct == 100 and total_in_module > 0),
            'is_current_module': any(l['is_current'] for l in lessons_view),
        })

    total_lessons = len(all_lessons_ordered)
    # ✅ FIX: is_completed OR quiz_passed
    completed_lessons = sum(
        1 for p in progress_map.values() if (p.is_completed or p.quiz_passed)
    )
    overall_pct = int((completed_lessons / total_lessons) * 100) if total_lessons else 0

    current_lesson = None
    if current_lesson_id:
        for lesson in all_lessons_ordered:
            if lesson.id == current_lesson_id:
                current_lesson = lesson
                break

    context = {
        'user': user,
        'course': course,
        'curriculum': curriculum,
        'total_lessons': total_lessons,
        'completed_lessons': completed_lessons,
        'overall_pct': overall_pct,
        'current_lesson': current_lesson,
    }
    return render(request, 'studentcourse/lessons.html', context)


@login_required(login_url='core:student_login')
def student_lesson_detail(request, slug, lesson_id):
    """
    صفحة الدرس الفردي — تجربة تعلم غامرة.
    """
    from django.shortcuts import get_object_or_404
    from .models import (
        Course, Module, Lesson, CourseAccess, LessonProgress, LessonQuiz,
    )
    import re

    user = request.user
    course = get_object_or_404(Course, slug=slug, is_active=True)

    has_access = CourseAccess.objects.filter(
        user=user, course=course, is_active=True,
    ).exists()

    if not has_access:
        messages.error(request, 'يجب الاشتراك في الدورة للوصول إلى الدروس.')
        return redirect('core:student_course_detail', slug=course.slug)

    lesson = get_object_or_404(
        Lesson.objects.select_related('module', 'module__course'),
        id=lesson_id,
        module__course=course,
    )

    modules_qs = (
        Module.objects
        .filter(course=course, is_published=True)
        .prefetch_related('lessons')
        .order_by('order', 'id')
    )

    progress_map = {
        p.lesson_id: p
        for p in LessonProgress.objects.filter(
            user=user, lesson__module__course=course,
        )
    }

    all_lessons_ordered = []
    for module in modules_qs:
        for lsn in module.lessons.all().order_by('order', 'id'):
            all_lessons_ordered.append(lsn)

    lesson_allowed = {}
    previous_completed = True
    for lsn in all_lessons_ordered:
        is_open = bool(lsn.is_open)
        allowed = is_open and previous_completed
        lesson_allowed[lsn.id] = allowed

        prog = progress_map.get(lsn.id)
        # ✅ FIX: is_completed OR quiz_passed
        this_completed = bool(prog and (prog.is_completed or prog.quiz_passed))
        previous_completed = this_completed

    if not lesson_allowed.get(lesson.id, False):
        messages.error(request, '🔒 يجب إكمال الدرس السابق أولاً للوصول إلى هذا الدرس.')
        return redirect('core:student_course_learn', slug=course.slug)

    prog, _ = LessonProgress.objects.get_or_create(
        user=user, lesson=lesson,
    )

    current_idx = None
    for i, lsn in enumerate(all_lessons_ordered):
        if lsn.id == lesson.id:
            current_idx = i
            break

    prev_lesson = all_lessons_ordered[current_idx - 1] if current_idx and current_idx > 0 else None
    next_lesson = all_lessons_ordered[current_idx + 1] if current_idx is not None and current_idx < len(all_lessons_ordered) - 1 else None

    # ✅ FIX: is_completed OR quiz_passed
    is_current_completed = bool(prog.is_completed or prog.quiz_passed)
    next_is_allowed = bool(next_lesson and lesson_allowed.get(next_lesson.id, False))

    has_quiz = LessonQuiz.objects.filter(lesson=lesson, is_active=True).exists()

    total_lessons = len(all_lessons_ordered)
    # ✅ FIX: is_completed OR quiz_passed
    completed_lessons = sum(
        1 for p in progress_map.values() if (p.is_completed or p.quiz_passed)
    )
    overall_pct = int((completed_lessons / total_lessons) * 100) if total_lessons else 0

    curriculum = []
    for module in modules_qs:
        lessons_view = []
        completed_in_module = 0
        for lsn in module.lessons.all().order_by('order', 'id'):
            p = progress_map.get(lsn.id)
            # ✅ FIX: is_completed OR quiz_passed
            lsn_completed = bool(p and (p.is_completed or p.quiz_passed))
            if lsn_completed:
                completed_in_module += 1

            lessons_view.append({
                'lesson': lsn,
                'is_completed': lsn_completed,
                'is_current': lsn.id == lesson.id,
                'is_allowed': lesson_allowed.get(lsn.id, False),
                'duration': lsn.duration_minutes or 0,
            })

        total_in_module = len(lessons_view)
        module_pct = int((completed_in_module / total_in_module) * 100) if total_in_module else 0

        curriculum.append({
            'module': module,
            'lessons': lessons_view,
            'total_lessons': total_in_module,
            'completed_lessons': completed_in_module,
            'percentage': module_pct,
            'is_completed': (module_pct == 100 and total_in_module > 0),
            'is_current_module': any(x['is_current'] for x in lessons_view),
        })

    lesson_position = 1
    for i, lsn in enumerate(lesson.module.lessons.all().order_by('order', 'id')):
        if lsn.id == lesson.id:
            lesson_position = i + 1
            break
    module_lessons_count = lesson.module.lessons.count()

    video_embed_url = ''
    video_source = 'none'

    if lesson.video_url:
        raw = (lesson.video_url or '').strip()

        yt_match = re.search(
            r'(?:youtube\.com/watch\?v=|youtu\.be/|youtube\.com/embed/)([A-Za-z0-9_-]{11})',
            raw,
        )
        if yt_match:
            video_embed_url = f'https://www.youtube.com/embed/{yt_match.group(1)}?rel=0'
            video_source = 'youtube'
        else:
            gd_match = re.search(
                r'drive\.google\.com/(?:file/d/|open\?id=|uc\?id=)([A-Za-z0-9_-]+)',
                raw,
            )
            if gd_match:
                video_embed_url = f'https://drive.google.com/file/d/{gd_match.group(1)}/preview'
                video_source = 'gdrive'
            elif raw.lower().endswith(('.mp4', '.webm', '.ogg', '.mov', '.m4v')):
                video_embed_url = raw
                video_source = 'direct'
            else:
                video_embed_url = raw
                video_source = 'direct'

    context = {
        'user': user,
        'course': course,
        'lesson': lesson,
        'curriculum': curriculum,
        'prev_lesson': prev_lesson,
        'next_lesson': next_lesson,
        'is_current_completed': is_current_completed,
        'next_is_allowed': next_is_allowed,
        'has_quiz': has_quiz,
        'total_lessons': total_lessons,
        'completed_lessons': completed_lessons,
        'overall_pct': overall_pct,
        'lesson_position': lesson_position,
        'module_lessons_count': module_lessons_count,
        'video_embed_url': video_embed_url,
        'video_source': video_source,
    }
    return render(request, 'studentcourse/lesson_detail.html', context)


from django.http import JsonResponse
from django.views.decorators.http import require_POST


@login_required(login_url='core:student_login')
@require_POST
def student_mark_lesson_complete(request, slug, lesson_id):
    """
    AJAX — تعليم الدرس كمكتمل (أو إلغاء الإكمال).
    """
    from django.shortcuts import get_object_or_404
    from .models import (
        Course, Lesson, CourseAccess, LessonProgress, LessonQuiz,
    )

    user = request.user
    course = get_object_or_404(Course, slug=slug, is_active=True)

    if not CourseAccess.objects.filter(user=user, course=course, is_active=True).exists():
        return JsonResponse({'success': False, 'error': 'لا تملك وصولاً لهذه الدورة.'}, status=403)

    lesson = get_object_or_404(Lesson, id=lesson_id, module__course=course)

    modules_qs = (
        Module.objects
        .filter(course=course, is_published=True)
        .prefetch_related('lessons')
        .order_by('order', 'id')
    )
    all_lessons = []
    for m in modules_qs:
        for l in m.lessons.all().order_by('order', 'id'):
            all_lessons.append(l)

    progress_map = {
        p.lesson_id: p
        for p in LessonProgress.objects.filter(user=user, lesson__module__course=course)
    }

    lesson_allowed = {}
    prev_done = True
    for l in all_lessons:
        lesson_allowed[l.id] = bool(l.is_open) and prev_done
        p = progress_map.get(l.id)
        # ✅ FIX: is_completed OR quiz_passed
        prev_done = bool(p and (p.is_completed or p.quiz_passed))

    if not lesson_allowed.get(lesson.id, False):
        return JsonResponse({'success': False, 'error': 'هذا الدرس مقفل.'}, status=403)

    quiz_exists = LessonQuiz.objects.filter(lesson=lesson, is_active=True).exists()

    prog, _ = LessonProgress.objects.get_or_create(user=user, lesson=lesson)

    # ✅ FIX: لو الاختبار مجتاز مسبقاً، الدرس مكتمل تلقائياً
    if prog.quiz_passed and not prog.is_completed:
        prog.is_completed = True
        prog.completed_at = timezone.now()
        prog.save(update_fields=['is_completed', 'completed_at'])

    # ✅ FIX: حالة "مكتمل" = is_completed OR quiz_passed
    new_state = not bool(prog.is_completed or prog.quiz_passed)

    if new_state:
        if quiz_exists and not prog.quiz_passed:
            return JsonResponse({
                'success': False,
                'error': 'يجب اجتياز اختبار الدرس أولاً.',
                'requires_quiz': True,
            }, status=400)

        prog.is_completed = True
        prog.completed_at = timezone.now()
        prog.save(update_fields=['is_completed', 'completed_at'])
    else:
        prog.is_completed = False
        prog.completed_at = None
        prog.save(update_fields=['is_completed', 'completed_at'])

    total_lessons = len(all_lessons)
    # ✅ FIX: is_completed OR quiz_passed
    completed_lessons = LessonProgress.objects.filter(
        user=user, lesson__module__course=course,
    ).filter(
        models_Q_completed_or_passed()
    ).count()
    pct = int((completed_lessons / total_lessons) * 100) if total_lessons else 0

    next_l = None
    for i, l in enumerate(all_lessons):
        if l.id == lesson.id and i < len(all_lessons) - 1:
            next_l = all_lessons[i + 1]
            break

    return JsonResponse({
        'success': True,
        'is_completed': bool(prog.is_completed or prog.quiz_passed),
        'percentage': pct,
        'next_lesson_id': next_l.id if next_l else None,
    })


# =========================================================
# QUIZ VIEWS
# =========================================================
from django.http import JsonResponse
from django.shortcuts import get_object_or_404, redirect, render
from django.urls import reverse
from django.utils import timezone
from django.views.decorators.http import require_POST, require_http_methods


@login_required(login_url='core:student_login')
@require_http_methods(["GET", "POST"])
def student_quiz_take(request, slug, lesson_id):
    """
    صفحة أداء اختبار الدرس.
    - GET  → تعرض الأسئلة
    - POST → تصحّح وترجع للنتيجة
    """
    from .models import (
        Course, Lesson, CourseAccess, LessonProgress,
        LessonQuiz, QuizQuestion, QuizAttempt, QuizAnswer,
    )

    user = request.user
    course = get_object_or_404(Course, slug=slug, is_active=True)

    if not CourseAccess.objects.filter(
        user=user, course=course, is_active=True
    ).exists():
        messages.error(request, 'يجب الاشتراك في الدورة للوصول إلى الاختبار.')
        return redirect('core:student_course_detail', slug=course.slug)

    lesson = get_object_or_404(
        Lesson.objects.select_related('module', 'module__course'),
        id=lesson_id, module__course=course,
    )

    quiz = LessonQuiz.objects.filter(lesson=lesson, is_active=True).first()
    if not quiz:
        messages.error(request, 'لا يوجد اختبار لهذا الدرس.')
        return redirect('core:student_lesson_detail', slug=course.slug, lesson_id=lesson.id)

    questions = quiz.questions.all().order_by('order', 'id')

    if not questions.exists():
        messages.error(request, 'الاختبار لا يحتوي على أسئلة بعد.')
        return redirect('core:student_lesson_detail', slug=course.slug, lesson_id=lesson.id)

    attempts_count = QuizAttempt.objects.filter(user=user, quiz=quiz).count()
    if quiz.max_attempts > 0 and attempts_count >= quiz.max_attempts:
        messages.error(request, f'لقد استنفدت عدد المحاولات المسموح بها ({quiz.max_attempts}).')
        return redirect('core:student_lesson_detail', slug=course.slug, lesson_id=lesson.id)

    # ============================================================
    # POST — تصحيح الإجابات
    # ============================================================
    if request.method == 'POST':
        total_q = questions.count()
        correct_count = 0

        attempt = QuizAttempt.objects.create(
            user=user,
            quiz=quiz,
            total_questions=total_q,
            started_at=timezone.now(),
        )

        for q in questions:
            selected = (request.POST.get(f'q_{q.id}') or '').strip().lower()
            if selected not in ('a', 'b', 'c', 'd'):
                selected = ''

            is_correct = (selected == q.correct_option)
            if is_correct:
                correct_count += 1

            QuizAnswer.objects.create(
                attempt=attempt,
                question=q,
                selected_option=selected,
                is_correct=is_correct,
            )

        score_pct = int((correct_count / total_q) * 100) if total_q else 0
        passed = score_pct >= quiz.pass_percentage

        attempt.correct_answers = correct_count
        attempt.score_percentage = score_pct
        attempt.passed = passed
        attempt.completed_at = timezone.now()
        attempt.save()

        prog, _ = LessonProgress.objects.get_or_create(user=user, lesson=lesson)
        prog.quiz_attempts_count = (prog.quiz_attempts_count or 0) + 1
        prog.quiz_best_score = max(prog.quiz_best_score or 0, score_pct)
        if passed:
            prog.quiz_passed = True
            prog.quiz_passed_at = timezone.now()
            # ✅ FIX: اجتياز الاختبار = إكمال الدرس تلقائياً (يفتح الدرس التالي)
            if not prog.is_completed:
                prog.is_completed = True
                prog.completed_at = timezone.now()
        prog.save()

        return redirect('core:student_quiz_result', slug=course.slug,
                        lesson_id=lesson.id, attempt_id=attempt.id)

    # ============================================================
    # GET — عرض الاختبار
    # ============================================================
    context = {
        'user': user,
        'course': course,
        'lesson': lesson,
        'quiz': quiz,
        'questions': questions,
        'attempts_count': attempts_count,
    }
    return render(request, 'studentcourse/quiz_take.html', context)


@login_required(login_url='core:student_login')
@require_http_methods(["GET"])
def student_quiz_result(request, slug, lesson_id, attempt_id):
    """
    صفحة نتيجة الاختبار — تعرض الدرجة والمراجعة الكاملة.
    """
    from .models import (
        Course, Lesson, CourseAccess, LessonQuiz,
        QuizAttempt, QuizAnswer,
    )

    user = request.user
    course = get_object_or_404(Course, slug=slug, is_active=True)

    if not CourseAccess.objects.filter(
        user=user, course=course, is_active=True
    ).exists():
        messages.error(request, 'يجب الاشتراك في الدورة للوصول إلى النتيجة.')
        return redirect('core:student_course_detail', slug=course.slug)

    lesson = get_object_or_404(
        Lesson.objects.select_related('module'),
        id=lesson_id, module__course=course,
    )

    quiz = get_object_or_404(LessonQuiz, lesson=lesson, is_active=True)

    attempt = get_object_or_404(
        QuizAttempt,
        id=attempt_id, user=user, quiz=quiz,
    )

    answers = (
        QuizAnswer.objects
        .filter(attempt=attempt)
        .select_related('question')
        .order_by('question__order', 'question__id')
    )

    wrong_count = sum(1 for a in answers if not a.is_correct)

    all_lessons = list(
        Lesson.objects
        .filter(module__course=course)
        .order_by('module__order', 'order', 'id')
    )
    prev_lesson = None
    next_lesson = None
    for i, l in enumerate(all_lessons):
        if l.id == lesson.id:
            if i > 0:
                prev_lesson = all_lessons[i - 1]
            if i < len(all_lessons) - 1:
                next_lesson = all_lessons[i + 1]
            break

    context = {
        'user': user,
        'course': course,
        'lesson': lesson,
        'quiz': quiz,
        'attempt': attempt,
        'answers': answers,
        'wrong_count': wrong_count,
        'prev_lesson': prev_lesson,
        'next_lesson': next_lesson,
    }
    return render(request, 'studentcourse/quiz_result.html', context)


# =========================================================
# STUDENT — Accomplishments / Certificates
# =========================================================
@login_required(login_url='core:student_login')
def student_accomplishments(request):
    """
    صفحة إنجازاتي — كل الكورسات اللي خلّصها الطالب 100%
    """
    from .models import (
        CourseAccess, Course, Lesson, LessonProgress,
    )

    user = request.user

    access_qs = (
        CourseAccess.objects
        .filter(user=user, is_active=True, course__is_active=True)
        .select_related('course')
        .order_by('-granted_at')
    )

    completed_courses = []
    total_completed_lessons = 0
    total_time_minutes = 0

    for access in access_qs:
        course = access.course

        total_lessons = Lesson.objects.filter(module__course=course).count()
        if total_lessons == 0:
            continue

        # ✅ FIX: is_completed OR quiz_passed
        completed_qs = LessonProgress.objects.filter(
            user=user,
            lesson__module__course=course,
        ).filter(
            models_Q_completed_or_passed()
        )

        completed_count = completed_qs.count()
        pct = int((completed_count / total_lessons) * 100)

        for p in completed_qs.select_related('lesson'):
            total_time_minutes += (p.lesson.duration_minutes or 0)

        total_completed_lessons += completed_count

        if pct >= 100:
            last_completed = completed_qs.order_by('-completed_at').first()
            completed_at = last_completed.completed_at if last_completed and last_completed.completed_at else access.granted_at

            cert_number = f"MS-{course.id:04d}-{user.id:04d}"

            completed_courses.append({
                'course': course,
                'completed_at': completed_at,
                'cert_number': cert_number,
                'total_lessons': total_lessons,
                'completed_lessons': completed_count,
                'total_modules': course.total_modules,
            })

    total_completed = len(completed_courses)
    total_certificates = total_completed
    total_hours = round(total_time_minutes / 60, 1) if total_time_minutes else 0

    milestones = []

    # ✅ FIX: is_completed OR quiz_passed
    recent_lessons = (
        LessonProgress.objects
        .filter(user=user)
        .filter(models_Q_completed_or_passed())
        .select_related('lesson', 'lesson__module', 'lesson__module__course')
        .order_by('-completed_at')[:4]
    )
    for p in recent_lessons:
        if p.completed_at:
            milestones.append({
                'icon': 'check_circle',
                'title': f"أكملت درس: {p.lesson.title}",
                'subtitle': p.lesson.module.course.title,
                'date': p.completed_at,
                'highlight': False,
            })

    if completed_courses:
        latest_cert = completed_courses[0]
        milestones.insert(0, {
            'icon': 'workspace_premium',
            'title': f"حصلت على شهادة: {latest_cert['course'].title}",
            'subtitle': f"رقم الشهادة: {latest_cert['cert_number']}",
            'date': latest_cert['completed_at'],
            'highlight': True,
        })

    milestones.sort(key=lambda m: m['date'], reverse=True)

    context = {
        'user': user,
        'completed_courses': completed_courses,
        'total_completed': total_completed,
        'total_certificates': total_certificates,
        'total_completed_lessons': total_completed_lessons,
        'total_hours': total_hours,
        'milestones': milestones[:6],
        'has_accomplishments': total_completed > 0,
    }
    return render(request, 'studentcourse/accomplishments.html', context)


# =========================================================
# STUDENT — Profile
# =========================================================
@login_required(login_url='core:student_login')
def student_profile(request):
    """
    صفحة الملف الشخصي للطالب.
    """
    from django.contrib import messages
    from django.contrib.auth import update_session_auth_hash
    from .models import (
        CourseAccess, LessonProgress, QuizAttempt, CoursePayment,
    )

    user = request.user

    if request.method == 'POST':
        action = (request.POST.get('action') or '').strip().lower()

        if action == 'update_profile':
            full_name = (request.POST.get('full_name') or '').strip()
            email     = (request.POST.get('email') or '').strip()

            errors = []
            if len(full_name) < 2:
                errors.append('الرجاء إدخال اسمك الكامل (حرفين على الأقل).')

            if errors:
                for e in errors:
                    messages.error(request, e)
                return redirect('core:student_profile')

            parts = full_name.split(' ', 1)
            user.first_name = parts[0]
            user.last_name = parts[1] if len(parts) > 1 else ''
            user.email = email
            user.save(update_fields=['first_name', 'last_name', 'email'])

            messages.success(request, '✅ تم تحديث بياناتك بنجاح.')
            return redirect('core:student_profile')

        if action == 'change_password':
            current_pass = request.POST.get('current_password') or ''
            new_pass     = request.POST.get('new_password') or ''
            confirm_pass = request.POST.get('confirm_password') or ''

            errors = []

            if not user.check_password(current_pass):
                errors.append('كلمة المرور الحالية غير صحيحة.')

            if len(new_pass) < 6:
                errors.append('كلمة المرور الجديدة يجب أن تكون 6 أحرف على الأقل.')

            if new_pass != confirm_pass:
                errors.append('كلمتا المرور الجديدتان غير متطابقتين.')

            if new_pass and current_pass and new_pass == current_pass:
                errors.append('كلمة المرور الجديدة يجب أن تختلف عن الحالية.')

            if errors:
                for e in errors:
                    messages.error(request, e)
                return redirect('core:student_profile')

            user.set_password(new_pass)
            user.save()
            update_session_auth_hash(request, user)

            messages.success(request, '🔐 تم تغيير كلمة المرور بنجاح.')
            return redirect('core:student_profile')

        return redirect('core:student_profile')

    owned_qs = CourseAccess.objects.filter(
        user=user, is_active=True, course__is_active=True,
    ).select_related('course')

    total_courses = owned_qs.count()

    completed_courses = 0
    total_lessons_all = 0
    total_completed_lessons = 0
    total_time_minutes = 0

    for access in owned_qs:
        course = access.course
        course_total = course.total_lessons

        if course_total == 0:
            continue

        # ✅ FIX: is_completed OR quiz_passed
        completed_qs = LessonProgress.objects.filter(
            user=user,
            lesson__module__course=course,
        ).filter(
            models_Q_completed_or_passed()
        )
        completed = completed_qs.count()

        total_lessons_all += course_total
        total_completed_lessons += completed

        for p in completed_qs.select_related('lesson'):
            total_time_minutes += (p.lesson.duration_minutes or 0)

        if course_total > 0 and completed >= course_total:
            completed_courses += 1

    total_quiz_attempts = QuizAttempt.objects.filter(user=user).count()
    passed_quiz_attempts = QuizAttempt.objects.filter(user=user, passed=True).count()

    total_certificates = completed_courses

    total_hours = round(total_time_minutes / 60, 1) if total_time_minutes else 0

    if total_lessons_all > 0:
        overall_pct = int((total_completed_lessons / total_lessons_all) * 100)
    else:
        overall_pct = 0

    initials = (
        (user.first_name[:1] if user.first_name else '') +
        (user.last_name[:1] if user.last_name else '')
    ).upper() or (user.phone_number[:2].upper() if user.phone_number else 'ST')

    full_name = f"{user.first_name} {user.last_name}".strip() or user.phone_number

    context = {
        'user': user,
        'full_name': full_name,
        'initials': initials,
        'total_courses': total_courses,
        'completed_courses': completed_courses,
        'total_completed_lessons': total_completed_lessons,
        'total_lessons_all': total_lessons_all,
        'total_certificates': total_certificates,
        'total_hours': total_hours,
        'overall_pct': overall_pct,
        'total_quiz_attempts': total_quiz_attempts,
        'passed_quiz_attempts': passed_quiz_attempts,
    }
    return render(request, 'studentcourse/profile.html', context)


# =========================================================
# STUDENT — Course Payment Picker (standalone page)
# =========================================================
@login_required(login_url='core:student_login')
def student_payment_picker(request):
    """
    صفحة الدفع المبسّطة.
    """
    from .models import Course, CourseAccess

    user = request.user

    courses = (
        Course.objects
        .filter(is_active=True, is_open=True)
        .order_by('-created_at')
    )

    owned_course_ids = set(
        CourseAccess.objects
        .filter(user=user, is_active=True)
        .values_list('course_id', flat=True)
    )

    payment_methods = [
        {
            'key': 'bankily',
            'name': 'بنكيلي',
            'name_en': 'Bankily',
            'account': '31708835',
            'logo': 'https://res.cloudinary.com/dobbzalqp/image/upload/v1784469744/rdhnjzqxyp4qmqsm40ck.png',
            'color': '#F97316',
        },
        {
            'key': 'masrivi',
            'name': 'مصرفي',
            'name_en': 'Masrivi',
            'account': '31708835',
            'logo': 'https://res.cloudinary.com/dobbzalqp/image/upload/v1784469739/wftfghzhkm16ndfcpuud.avif',
            'color': '#0EA5E9',
        },
        {
            'key': 'bim',
            'name': 'بيم بانك',
            'name_en': 'BIM Bank',
            'account': '31708835',
            'logo': 'https://res.cloudinary.com/dobbzalqp/image/upload/v1784469733/ay8ln66pk15asfkvp28h.jpg',
            'color': '#1D4ED8',
        },
        {
            'key': 'sedad',
            'name': 'سداد',
            'name_en': 'Sedad',
            'account': '41882214',
            'logo': 'https://res.cloudinary.com/dobbzalqp/image/upload/v1789464497/yau8yruich0sebr18qax.jpg',
            'color': '#16A34A',
        },
    ]

    student_name = user.first_name or user.phone_number or user.username
    student_phone = user.phone_number or ''

    context = {
        'user': user,
        'courses': courses,
        'owned_course_ids': list(owned_course_ids),
        'payment_methods': payment_methods,
        'student_name': student_name,
        'student_phone': student_phone,
        'whatsapp_number': '22231708835',
    }
    return render(request, 'studentcourse/payment_picker.html', context)