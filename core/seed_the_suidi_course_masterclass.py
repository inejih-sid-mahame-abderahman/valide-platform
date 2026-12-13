# core/seed_english_masterclass_course.py
"""
Seed: English Learning Masterclass (Re7la Platform)
- Course
- 5 Modules
- 19 Lessons (with real Google Drive video links)
- 19 Quizzes (one per lesson, questions in Arabic)
- Real, logical quiz questions (not AI-generated filler)
"""

import os
import sys
import django

# ---------- Setup Django ----------
BASE_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, BASE_DIR)

os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'valide.settings')
django.setup()

from decimal import Decimal
from core.models import (
    Course, Module, Lesson,
    LessonQuiz, QuizQuestion,
)


# =========================================================
# CONSTANTS
# =========================================================

COURSE_SLUG = 'english-learning-masterclass'

COURSE_THUMBNAIL = (
    'https://res.cloudinary.com/dobbzalqp/image/upload/v1796053003/rchfvdqiar1ceghynsnh.png'
)

LESSON_THUMBNAIL = (
    'https://res.cloudinary.com/dobbzalqp/image/upload/v1796053114/myd2avbdy0osohyc4tnc.png'
)

# Video links — kept exactly as provided (batch/evenly distributed across 19 lessons)
LESSON_VIDEOS = {
    1:  'https://drive.google.com/file/d/1QrJufa3UCn6X_B_sA3mi99WuZMt2fb_3/view?usp=drive_link',
    2:  'https://drive.google.com/file/d/1p9TsWP1NVKEqC_yM4bqzHcS1AXrN7Plk/view?usp=drive_link',
    3:  'https://drive.google.com/file/d/1jjT7ToifYHiyBqzResnJq-pb7_6F7KW3/view?usp=drive_link',
    4:  'https://drive.google.com/file/d/1ni18_zAdNNUNIRXFGDUNZ_OeNBH4fQS-/view?usp=drive_link',
    5:  'https://drive.google.com/file/d/1hkWk7KLKSQNg44eXByMwH-xSEKm2J25S/view?usp=drive_link',
    6:  'https://drive.google.com/file/d/1vwLfgM3ZML3XkxlFmZETHKHILjD2Pze2/view?usp=drive_link',
    7:  'https://drive.google.com/file/d/1V-B0B9h2pPRNde_wQEOhxPUv3QMV9NMp/view?usp=drive_link',
    8:  'https://drive.google.com/file/d/1eLtvD3-SUKLx3_lwPjqDHlvit9eff6Sn/view?usp=drive_link',
    9:  'https://drive.google.com/file/d/1DSKgm049kJ6TdEA1C9uNaoqJEJ5teFIq/view?usp=drive_link',
    10: 'https://drive.google.com/file/d/1ieisQUEO5Ae9QYQdC31FqzrB5uHDBNzj/view?usp=drive_link',
    11: 'https://drive.google.com/file/d/1mnu3g8hmzN4kT0eCLwIAe715pd4TynW5/view?usp=drive_link',
    12: 'https://drive.google.com/file/d/1Zd4ziQF8slQo1xLeiVHYhAGdv6Yq6bvL/view?usp=drive_link',
    13: 'https://drive.google.com/file/d/1l88oTG6lD22EiyNCpQbRIg7Zhsa7zLsX/view?usp=drive_link',
    14: 'https://drive.google.com/file/d/1I1MtiWYdFASfMDx6fs5XKfTScf4yli05/view?usp=drive_link',
    15: 'https://drive.google.com/file/d/1y9wlvpdeG_CEutd2uF_e-f1Ry8tsPrDt/view?usp=drive_link',
    16: 'https://drive.google.com/file/d/15l1dPDUKRDut52gUgjc-Nkru7C7RWi0B/view?usp=drive_link',
    17: 'https://drive.google.com/file/d/1aJZwCZIZsglWzpopsMudddZzdBxIDz49/view?usp=drive_link',
    # Lessons 18-19 reuse the last two (batch distribution)
    18: 'https://drive.google.com/file/d/15l1dPDUKRDut52gUgjc-Nkru7C7RWi0B/view?usp=drive_link',
    19: 'https://drive.google.com/file/d/1aJZwCZIZsglWzpopsMudddZzdBxIDz49/view?usp=drive_link',
}

# Test URLs (used in Lesson 2)
TEST_URLS = {
    'skill_test': 'https://engllishskillstest.netlify.app/',
    'learning_type': 'https://learningtypestest.netlify.app/',
    'level_test': 'https://englishleveltest101.netlify.app/',
    'goal_test': 'https://celadon-begonia-37b3a2.netlify.app/',
}


# =========================================================
# HELPERS
# =========================================================

def _clear_existing():
    old = Course.objects.filter(slug=COURSE_SLUG).first()
    if old:
        print(f"🗑️  Deleting existing course: {old.title}")
        old.delete()


def _create_quiz(lesson, quiz_title, pass_percentage, questions):
    quiz, _ = LessonQuiz.objects.update_or_create(
        lesson=lesson,
        defaults={
            'title': quiz_title,
            'description': f'Quiz du cours: {lesson.title}',
            'pass_percentage': pass_percentage,
            'is_active': True,
            'max_attempts': 0,
        }
    )
    quiz.questions.all().delete()
    for i, q in enumerate(questions, start=1):
        QuizQuestion.objects.create(
            quiz=quiz,
            question_text=q['q'],
            option_a=q['a'],
            option_b=q['b'],
            option_c=q.get('c', ''),
            option_d=q.get('d', ''),
            correct_option=q['correct'],
            explanation=q.get('explain', ''),
            order=i,
        )


# =========================================================
# COURSE CONTENT
# =========================================================

def build_course():
    print("=" * 60)
    print("🌱 Seeding: English Learning Masterclass (Re7la)")
    print("=" * 60)

    _clear_existing()

    # ---------- COURSE ----------
    course = Course.objects.create(
        title='الماستر كلاس الشامل في تعلم الإنجليزية',
        slug=COURSE_SLUG,
        short_description=(
            'دورة شاملة تأخذك من الصفر إلى خطة تعلم إنجليزية واضحة ومخصصة لك — '
            'خريطة طريق كاملة، لا وعد بالطلاقة في شهر.'
        ),
        full_description=(
            "هذه ليست دورة عادية لتعلم الإنجليزية — هذه خريطة طريق (Roadmap) كاملة "
            "بُنيت من تجربة حقيقية. ستتعلم فيها:\n\n"
            "• لماذا تتعلم الإنجليزية فعلًا (دوافعك الحقيقية).\n"
            "• اختبارات تحدد مستواك ونوع تعلمك وأهدافك.\n"
            "• كيف تدير وقتك حتى لو كنت موظفًا أو طالبًا مشغولًا.\n"
            "• المهارات الأربع: الكتابة، الاستماع، القراءة، التحدث.\n"
            "• أفضل الأدوات: الذكاء الاصطناعي، المواقع، الكتب، التطبيقات.\n"
            "• خطة يومية وشهرية وسنوية مخصصة لك.\n"
            "• كيف تلتزم ولا تتوقف بعد أسبوعين.\n"
            "• الأخطاء الشائعة التي وقع فيها المؤسس نفسه وكيف تتجنبها.\n\n"
            "الدورة مبنية على مبدأ: نحن نعمل عملنا ونتوكل على الله — "
            "نعطيك كل شيء، ويبقى عليك أنت أن تبدأ وتلتزم."
        ),
        thumbnail_url=COURSE_THUMBNAIL,
        intro_video_url='',
        price=Decimal('500.00'),
        old_price=Decimal('15000.00'),
        is_open=True,
        is_active=True,
        total_students=0,
    )
    print(f"✅ Course created: {course.title}")

    # =========================================================
    # MODULE 1 — Introduction
    # =========================================================
    m1 = Module.objects.create(
        course=course,
        title='الوحدة 1: مقدمة',
        description=(
            'مرحبًا بك في الرحلة، ثم لماذا الإنجليزية وما دوافعك الحقيقية، '
            'وأخيرًا كيف تدير وقتك أثناء التعلم.'
        ),
        order=1,
        is_open=True,
        is_published=True,
    )
    print("✅ Module 1 created")

    # ---------- Lesson 1 ----------
    l1 = Lesson.objects.create(
        module=m1,
        title='الدرس 1: مقدمة — ما هي هذه الدورة وما تتوقعه',
        description=(
            'نرحب بك في الرحلة، نوضح أن هذه خريطة طريق وليست وعدًا بالطلاقة في شهر، '
            'ثم نعرض هيكل الدورة الكامل وكيف سنربط النقاط.'
        ),
        order=1,
        video_url=LESSON_VIDEOS[1],
        content_html=(
            '<h2>مرحبًا بك في رحلتك</h2>'
            '<p>هذه الدورة هي <strong>خريطة طريق</strong>، ليست وعدًا بالطلاقة '
            'في يوم أو شهر. سنبني معًا أساسًا صحيحًا.</p>'
            '<h3>هيكل الدورة:</h3>'
            '<ul>'
            '<li>الوحدة 1: مقدمة، الدوافع، إدارة الوقت.</li>'
            '<li>الوحدة 2: المهارات الأربع (كتابة، استماع، قراءة، تحدث).</li>'
            '<li>الوحدة 3: الأدوات والدراسات (AI، مواقع، كتب، تطبيقات).</li>'
            '<li>الوحدة 4: الخطة السنوية والالتزام.</li>'
            '<li>الوحدة 5: الأخطاء الشائعة والختام.</li>'
            '</ul>'
            '<p><strong>ملاحظة:</strong> نحن نعمل عملنا ونتوكل على الله — '
            'نعطيك كل شيء، ويبقى عليك أنت أن تبدأ وتلتزم.</p>'
        ),
        duration_minutes=10,
        is_open=True,
        is_preview=True,
    )
    print("  📘 Lesson 1 created")

    _create_quiz(
        lesson=l1,
        quiz_title='اختبار 1: مقدمة الدورة',
        pass_percentage=70,
        questions=[
            {
                'q': 'ما هي هذه الدورة؟',
                'a': 'دورة برمجة',
                'b': 'خريطة طريق لتعلم الإنجليزية',
                'c': 'دورة تصميم',
                'd': 'دورة طبخ',
                'correct': 'b',
                'explain': 'الدورة هي خريطة طريق لتعلم الإنجليزية.',
            },
            {
                'q': 'هل الدورة تعدك بالطلاقة في شهر؟',
                'a': 'نعم',
                'b': 'لا، هي خريطة طريق',
                'c': 'نعم في أسبوع',
                'd': 'لا يوجد وعد',
                'correct': 'b',
                'explain': 'الدورة خريطة طريق وليست وعدًا بالطلاقة في وقت قصير.',
            },
            {
                'q': 'كم وحدة في الدورة؟',
                'a': '3',
                'b': '4',
                'c': '5',
                'd': '10',
                'correct': 'c',
                'explain': '5 وحدات.',
            },
            {
                'q': 'ما هي الوحدة الثانية؟',
                'a': 'المهارات الأربع',
                'b': 'الأدوات',
                'c': 'الخطة',
                'd': 'الختام',
                'correct': 'a',
                'explain': 'الوحدة الثانية: المهارات الأربع.',
            },
            {
                'q': 'ما المبدأ الأساسي للدورة؟',
                'a': 'نحن نعمل عملنا ونتوكل على الله',
                'b': 'الطلاقة مضمونة',
                'c': 'لا حاجة للعمل',
                'd': 'كل شيء سهل',
                'correct': 'a',
                'explain': 'نعمل عملنا ونتوكل على الله.',
            },
        ],
    )
    print("    ✍️  Quiz added (5 questions)")

    # ---------- Lesson 2 ----------
    l2 = Lesson.objects.create(
        module=m1,
        title='الدرس 2: لماذا الإنجليزية؟ وما دوافعك الحقيقية؟',
        description=(
            'نبدأ بسؤال: لماذا تريد تعلم الإنجليزية فعلًا؟ ثم نجري اختبارات '
            'تحدد مستواك، نوع تعلمك، وأهدافك الحقيقية — لأن البدء بدون هذه '
            'الخطوات خطأ كبير.'
        ),
        order=2,
        video_url=LESSON_VIDEOS[2],
        content_html=(
            '<h2>لماذا الإنجليزية؟</h2>'
            '<p>قبل أن تبدأ، عليك أن تعرف <strong>لماذا</strong> تتعلم. '
            'الدافع الحقيقي هو ما سيستمر معك.</p>'
            '<h3>اختبارات مهمة (افعلها الآن):</h3>'
            '<ul>'
            f'<li><a href="{TEST_URLS["skill_test"]}" target="_blank">اختبار المهارات</a></li>'
            f'<li><a href="{TEST_URLS["learning_type"]}" target="_blank">اختبار نوع التعلم</a></li>'
            f'<li><a href="{TEST_URLS["level_test"]}" target="_blank">اختبار المستوى</a></li>'
            f'<li><a href="{TEST_URLS["goal_test"]}" target="_blank">اختبار الأهداف</a></li>'
            '</ul>'
            '<p><strong>تحذير:</strong> البدء بدون تحديد الدافع والمستوى '
            'والهدف هو خطأ كبير. لا تبدأ قبل أن تعرف أين أنت وأين تريد أن تصل.</p>'
        ),
        duration_minutes=14,
        is_open=True,
    )
    print("  📘 Lesson 2 created")

    _create_quiz(
        lesson=l2,
        quiz_title='اختبار 2: الدوافع والأهداف',
        pass_percentage=70,
        questions=[
            {
                'q': 'لماذا يجب أن تعرف دوافعك؟',
                'a': 'لأنها ما سيستمر معك',
                'b': 'لا حاجة',
                'c': 'لأنها تجعلك أذكى',
                'd': 'لا شيء',
                'correct': 'a',
                'explain': 'الدافع الحقيقي هو ما يستمر معك.',
            },
            {
                'q': 'ما أول خطوة قبل البدء في التعلم؟',
                'a': 'شراء كتب',
                'b': 'تحديد الدافع والمستوى والهدف',
                'c': 'تحميل تطبيقات',
                'd': 'مشاهدة أفلام',
                'correct': 'b',
                'explain': 'تحديد الدافع والمستوى والهدف هو الخطوة الأولى.',
            },
            {
                'q': 'لماذا نجري اختبارات المستوى؟',
                'a': 'لنعرف أين نحن وأين نريد أن نصل',
                'b': 'للتسلية',
                'c': 'لا فائدة منها',
                'd': 'لأنها إجبارية',
                'correct': 'a',
                'explain': 'لنعرف مستوانا ونحدد هدفنا.',
            },
            {
                'q': 'البدء بدون تحديد الهدف هو:',
                'a': 'خطأ كبير',
                'b': 'صحيح',
                'c': 'مفيد',
                'd': 'لا يهم',
                'correct': 'a',
                'explain': 'البدء بدون هدف خطأ كبير.',
            },
            {
                'q': 'ما أنواع الاختبارات المذكورة؟',
                'a': 'المهارات، نوع التعلم، المستوى، الأهداف',
                'b': 'الرياضيات فقط',
                'c': 'الطبخ',
                'd': 'لا اختبارات',
                'correct': 'a',
                'explain': 'المهارات، نوع التعلم، المستوى، الأهداف.',
            },
        ],
    )
    print("    ✍️  Quiz added (5 questions)")

    # ---------- Lesson 3 ----------
    l3 = Lesson.objects.create(
        module=m1,
        title='الدرس 3: كيف تدير وقتك أثناء التعلم',
        description=(
            'سنتعمق في إدارة الوقت: سواء كنت موظفًا أو طالبًا أو مشغولًا جدًا، '
            'كيف تخصص وقتًا يوميًا للتعلم، وكيف تتعامل مع الأيام السيئة دون '
            'فقدان الزخم.'
        ),
        order=3,
        video_url=LESSON_VIDEOS[3],
        content_html=(
            '<h2>إدارة الوقت</h2>'
            '<p>سواء كنت موظفًا، طالبًا، أو مشغولًا جدًا — يمكنك دائمًا '
            'توفير وقت يومي للتعلم.</p>'
            '<h3>مبادئ أساسية:</h3>'
            '<ul>'
            '<li>ابدأ بـ 15-30 دقيقة يوميًا.</li>'
            '<li>اربط التعلم بعادة موجودة (بعد القهوة مثلًا).</li>'
            '<li>تخلص من المشتتات أثناء التعلم.</li>'
            '<li>في الأيام السيئة: 5 دقائق أفضل من صفر.</li>'
            '</ul>'
            '<p><strong>القاعدة الذهبية:</strong> لا تكسر السلسلة.</p>'
        ),
        duration_minutes=12,
        is_open=True,
    )
    print("  📘 Lesson 3 created")

    _create_quiz(
        lesson=l3,
        quiz_title='اختبار 3: إدارة الوقت',
        pass_percentage=70,
        questions=[
            {
                'q': 'كم دقيقة يُنصح بالبدء يوميًا؟',
                'a': '15-30 دقيقة',
                'b': '5 ساعات',
                'c': 'دقيقة',
                'd': 'لا شيء',
                'correct': 'a',
                'explain': 'ابدأ بـ 15-30 دقيقة يوميًا.',
            },
            {
                'q': 'ماذا تفعل في اليوم السيئ؟',
                'a': 'تتوقف تمامًا',
                'b': '5 دقائق أفضل من صفر',
                'c': 'تنتظر يومًا آخر',
                'd': 'تستسلم',
                'correct': 'b',
                'explain': '5 دقائق أفضل من صفر.',
            },
            {
                'q': 'كيف تربط التعلم بعادة؟',
                'a': 'بعد القهوة مثلًا',
                'b': 'لا تربطه',
                'c': 'في أي وقت',
                'd': 'لا يهم',
                'correct': 'a',
                'explain': 'اربطه بعادة موجودة مثل القهوة.',
            },
            {
                'q': 'ما القاعدة الذهبية؟',
                'a': 'لا تكسر السلسلة',
                'b': 'توقف كل أسبوع',
                'c': 'ادرس مرة في الشهر',
                'd': 'لا تدرس',
                'correct': 'a',
                'explain': 'لا تكسر السلسلة.',
            },
            {
                'q': 'ماذا تفعل بالمشتتات؟',
                'a': 'تتخلص منها أثناء التعلم',
                'b': 'تتركها',
                'c': 'تزيدها',
                'd': 'لا يهم',
                'correct': 'a',
                'explain': 'تخلص من المشتتات أثناء التعلم.',
            },
        ],
    )
    print("    ✍️  Quiz added (5 questions)")

    # =========================================================
    # MODULE 2 — English Skills
    # =========================================================
    m2 = Module.objects.create(
        course=course,
        title='الوحدة 2: مهارات الإنجليزية',
        description=(
            'مقدمة المهارات الأربع، ثم الكتابة، الاستماع، القراءة، والتحدث — '
            'كل مهارة في درس مستقل.'
        ),
        order=2,
        is_open=True,
        is_published=True,
    )
    print("✅ Module 2 created")

    # ---------- Lesson 4 ----------
    l4 = Lesson.objects.create(
        module=m2,
        title='الدرس 4: مقدمة المهارات الأربع — من تبدأ؟',
        description=(
            'مقدمة للمهارات الأربع: الكتابة، الاستماع، القراءة، التحدث. '
            'نوضح أي مهارة تبدأ بها حسب هدفك ونقاط ضعفك.'
        ),
        order=1,
        video_url=LESSON_VIDEOS[4],
        content_html=(
            '<h2>المهارات الأربع</h2>'
            '<ul>'
            '<li>الكتابة (Writing)</li>'
            '<li>الاستماع (Listening)</li>'
            '<li>القراءة (Reading)</li>'
            '<li>التحدث (Speaking)</li>'
            '</ul>'
            '<h3>من تبدأ؟</h3>'
            '<p>يعتمد على هدفك:</p>'
            '<ul>'
            '<li>هدفك التحدث؟ ابدأ بالاستماع ثم التحدث.</li>'
            '<li>هدفك أكاديمي؟ ابدأ بالقراءة والكتابة.</li>'
            '<li>هدفك عام؟ ابدأ بالاستماع والقراءة.</li>'
            '</ul>'
        ),
        duration_minutes=10,
        is_open=True,
    )
    print("  📘 Lesson 4 created")

    _create_quiz(
        lesson=l4,
        quiz_title='اختبار 4: المهارات الأربع',
        pass_percentage=70,
        questions=[
            {
                'q': 'ما هي المهارات الأربع؟',
                'a': 'كتابة، استماع، قراءة، تحدث',
                'b': 'رياضيات، علوم',
                'c': 'طبخ، رسم',
                'd': 'لا شيء',
                'correct': 'a',
                'explain': 'المهارات الأربع: كتابة، استماع، قراءة، تحدث.',
            },
            {
                'q': 'إذا كان هدفك التحدث، بماذا تبدأ؟',
                'a': 'بالاستماع ثم التحدث',
                'b': 'بالكتابة فقط',
                'c': 'بالقراءة فقط',
                'd': 'لا شيء',
                'correct': 'a',
                'explain': 'ابدأ بالاستماع ثم التحدث.',
            },
            {
                'q': 'إذا كان هدفك أكاديميًا، بماذا تبدأ؟',
                'a': 'بالقراءة والكتابة',
                'b': 'بالتحدث',
                'c': 'بالاستماع فقط',
                'd': 'لا شيء',
                'correct': 'a',
                'explain': 'القراءة والكتابة للأهداف الأكاديمية.',
            },
            {
                'q': 'لماذا نحدد الهدف قبل اختيار المهارة؟',
                'a': 'لأن كل هدف له بداية مختلفة',
                'b': 'لا سبب',
                'c': 'لأنها إجبارية',
                'd': 'لا يهم',
                'correct': 'a',
                'explain': 'كل هدف له بداية مختلفة.',
            },
            {
                'q': 'ما المهارة الأصعب عادة؟',
                'a': 'التحدث',
                'b': 'القراءة',
                'c': 'الكتابة',
                'd': 'لا شيء',
                'correct': 'a',
                'explain': 'التحدث عادة الأصعب.',
            },
        ],
    )
    print("    ✍️  Quiz added (5 questions)")

    # ---------- Lesson 5 ----------
    l5 = Lesson.objects.create(
        module=m2,
        title='الدرس 5: الكتابة — كيف تحصل على المفردات بدل الحفظ',
        description=(
            'لا يمكنك الكتابة بدون مفردات. في هذا الدرس نتعلم أفضل طرق اكتساب '
            'المفردات بدل الحفظ الأعمى، ثم ننتقل من الكلمات إلى الفقرة ثم '
            'إلى التدوين (Journaling).'
        ),
        order=2,
        video_url=LESSON_VIDEOS[5],
        content_html=(
            '<h2>الكتابة والمفردات</h2>'
            '<p>لا كتابة بدون مفردات. لكن الحفظ الأعمى ليس الحل.</p>'
            '<h3>أفضل طرق اكتساب المفردات:</h3>'
            '<ul>'
            '<li>القراءة والاستماع في سياق حقيقي.</li>'
            '<li>تدوين الكلمات الجديدة مع جملة.</li>'
            '<li>استخدام الكلمة في جملة من إنشائك.</li>'
            '<li>التكرار المتباعد (Spaced Repetition).</li>'
            '</ul>'
            '<h3>مراحل الكتابة:</h3>'
            '<ol>'
            '<li>كلمات مفردة.</li>'
            '<li>جمل قصيرة.</li>'
            '<li>فقرة كاملة.</li>'
            '<li>تدوين يومي (Journaling).</li>'
            '</ol>'
        ),
        duration_minutes=15,
        is_open=True,
    )
    print("  📘 Lesson 5 created")

    _create_quiz(
        lesson=l5,
        quiz_title='اختبار 5: الكتابة والمفردات',
        pass_percentage=70,
        questions=[
            {
                'q': 'هل يمكن الكتابة بدون مفردات؟',
                'a': 'لا',
                'b': 'نعم',
                'c': 'أحيانًا',
                'd': 'لا يهم',
                'correct': 'a',
                'explain': 'لا كتابة بدون مفردات.',
            },
            {
                'q': 'ما أفضل طريقة لاكتساب المفردات؟',
                'a': 'الحفظ الأعمى',
                'b': 'القراءة والاستماع في سياق',
                'c': 'النسخ',
                'd': 'لا شيء',
                'correct': 'b',
                'explain': 'السياق الحقيقي أفضل من الحفظ.',
            },
            {
                'q': 'ما أول مرحلة في الكتابة؟',
                'a': 'كلمات مفردة',
                'b': 'فقرة كاملة',
                'c': 'كتاب',
                'd': 'مقال',
                'correct': 'a',
                'explain': 'نبدأ بالكلمات المفردة.',
            },
            {
                'q': 'ما آخر مرحلة في الكتابة؟',
                'a': 'التدوين اليومي',
                'b': 'الكلمات',
                'c': 'الجمل',
                'd': 'لا شيء',
                'correct': 'a',
                'explain': 'التدوين اليومي (Journaling).',
            },
            {
                'q': 'ما هو Spaced Repetition؟',
                'a': 'التكرار المتباعد',
                'b': 'النسخ',
                'c': 'الحفظ مرة واحدة',
                'd': 'لا شيء',
                'correct': 'a',
                'explain': 'التكرار المتباعد.',
            },
        ],
    )
    print("    ✍️  Quiz added (5 questions)")

    # ---------- Lesson 6 ----------
    l6 = Lesson.objects.create(
        module=m2,
        title='الدرس 6: مهارة الاستماع — كيف تستمع فعلًا',
        description=(
            'نتعلم كيف نستمع ونربط الاستماع بالكتابة، ثم نقدم أفضل منهجيات '
            'الاستماع: كيف تستمع فعلًا بدل مجرد التقاط الكلمات، ونقدم '
            'منهجية الـ Shadowing.'
        ),
        order=3,
        video_url=LESSON_VIDEOS[6],
        content_html=(
            '<h2>الاستماع</h2>'
            '<p>الاستماع ليس مجرد التقاط الكلمات — بل فهم المعنى.</p>'
            '<h3>منهجيات:</h3>'
            '<ul>'
            '<li>الاستماع النشط (Active Listening).</li>'
            '<li>الاستماع مع النص (Transcript).</li>'
            '<li>Shadowing: تكرار ما تسمعه بصوت عالٍ.</li>'
            '<li>ربط الاستماع بالكتابة (تدوين ما تسمع).</li>'
            '</ul>'
        ),
        duration_minutes=14,
        is_open=True,
    )
    print("  📘 Lesson 6 created")

    _create_quiz(
        lesson=l6,
        quiz_title='اختبار 6: الاستماع',
        pass_percentage=70,
        questions=[
            {
                'q': 'ما هو الاستماع النشط؟',
                'a': 'التركيز والفهم',
                'b': 'الاستماع مع النوم',
                'c': 'لا شيء',
                'd': 'النسخ',
                'correct': 'a',
                'explain': 'الاستماع النشط = تركيز وفهم.',
            },
            {
                'q': 'ما هو Shadowing؟',
                'a': 'تكرار ما تسمعه بصوت عالٍ',
                'b': 'الكتابة',
                'c': 'القراءة',
                'd': 'لا شيء',
                'correct': 'a',
                'explain': 'Shadowing = تكرار ما تسمعه بصوت عالٍ.',
            },
            {
                'q': 'كيف تربط الاستماع بالكتابة؟',
                'a': 'تدون ما تسمع',
                'b': 'لا تربط',
                'c': 'تنسخ',
                'd': 'لا شيء',
                'correct': 'a',
                'explain': 'تدون ما تسمعه.',
            },
            {
                'q': 'لماذا نستخدم النص (Transcript)؟',
                'a': 'للفهم والمقارنة',
                'b': 'للتسلية',
                'c': 'لا فائدة',
                'd': 'للنسخ',
                'correct': 'a',
                'explain': 'النص يساعد على الفهم والمقارنة.',
            },
            {
                'q': 'ما الهدف من الاستماع؟',
                'a': 'فهم المعنى',
                'b': 'التقاط كل كلمة فقط',
                'c': 'النسخ',
                'd': 'لا شيء',
                'correct': 'a',
                'explain': 'الهدف فهم المعنى.',
            },
        ],
    )
    print("    ✍️  Quiz added (5 questions)")

    # ---------- Lesson 7 ----------
    l7 = Lesson.objects.create(
        module=m2,
        title='الدرس 7: مهارة القراءة — كيف تقرأ',
        description=(
            'نتعلم كيف نقرأ ونربط القراءة بالكتابة والاستماع، ونطور عادة '
            'القراءة حتى لو لم تكن قد قرأت من قبل.'
        ),
        order=4,
        video_url=LESSON_VIDEOS[7],
        content_html=(
            '<h2>القراءة</h2>'
            '<p>القراءة تبني المفردات والتراكيب.</p>'
            '<h3>استراتيجيات:</h3>'
            '<ul>'
            '<li>ابدأ بنصوص قصيرة سهلة.</li>'
            '<li>اقرأ يوميًا ولو 10 دقائق.</li>'
            '<li>دون الكلمات الجديدة.</li>'
            '<li>اربط القراءة بالكتابة (لخص ما قرأت).</li>'
            '</ul>'
            '<h3>كيف تبني عادة القراءة؟</h3>'
            '<ul>'
            '<li>ابدأ صغيرًا.</li>'
            '<li>اربطها بعادة موجودة.</li>'
            '<li>اختر مواضيع تهمك.</li>'
            '</ul>'
        ),
        duration_minutes=12,
        is_open=True,
    )
    print("  📘 Lesson 7 created")

    _create_quiz(
        lesson=l7,
        quiz_title='اختبار 7: القراءة',
        pass_percentage=70,
        questions=[
            {
                'q': 'كيف تبدأ القراءة؟',
                'a': 'بنصوص قصيرة سهلة',
                'b': 'بكتب صعبة',
                'c': 'لا تبدأ',
                'd': 'لا شيء',
                'correct': 'a',
                'explain': 'ابدأ بنصوص قصيرة سهلة.',
            },
            {
                'q': 'كم دقيقة يُنصح بالقراءة يوميًا؟',
                'a': '10 دقائق',
                'b': '5 ساعات',
                'c': 'دقيقة',
                'd': 'لا شيء',
                'correct': 'a',
                'explain': '10 دقائق يوميًا تكفي للبداية.',
            },
            {
                'q': 'كيف تربط القراءة بالكتابة؟',
                'a': 'تلخص ما قرأت',
                'b': 'لا تربط',
                'c': 'تنسخ',
                'd': 'لا شيء',
                'correct': 'a',
                'explain': 'تلخص ما قرأت.',
            },
            {
                'q': 'كيف تبني عادة القراءة؟',
                'a': 'ابدأ صغيرًا واربطها بعادة',
                'b': 'اقرأ كتابًا كاملًا في يوم',
                'c': 'لا تقرأ',
                'd': 'لا شيء',
                'correct': 'a',
                'explain': 'ابدأ صغيرًا واربطها بعادة.',
            },
            {
                'q': 'ماذا تفعل بالكلمات الجديدة؟',
                'a': 'تدونها',
                'b': 'تتجاهلها',
                'c': 'تنساها',
                'd': 'لا شيء',
                'correct': 'a',
                'explain': 'دون الكلمات الجديدة.',
            },
        ],
    )
    print("    ✍️  Quiz added (5 questions)")

    # ---------- Lesson 8 ----------
    l8 = Lesson.objects.create(
        module=m2,
        title='الدرس 8: مهارة التحدث — كيف تتحدث',
        description=(
            'أصعب مهارة: التحدث. نتناول كيف تتغلب على الخوف من التحدث، '
            'صدمة الأخطاء، وكيف تبدأ فعليًا.'
        ),
        order=5,
        video_url=LESSON_VIDEOS[8],
        content_html=(
            '<h2>التحدث</h2>'
            '<p>الخوف من التحدث طبيعي. لكن الأخطاء جزء من التعلم.</p>'
            '<h3>خطوات:</h3>'
            '<ul>'
            '<li>تحدث مع نفسك بصوت عالٍ.</li>'
            '<li>سجل صوتك واستمع.</li>'
            '<li>ابحث عن شريك محادثة.</li>'
            '<li>لا تخف من الأخطاء — كل خطأ خطوة للأمام.</li>'
            '</ul>'
        ),
        duration_minutes=14,
        is_open=True,
    )
    print("  📘 Lesson 8 created")

    _create_quiz(
        lesson=l8,
        quiz_title='اختبار 8: التحدث',
        pass_percentage=70,
        questions=[
            {
                'q': 'هل الخوف من التحدث طبيعي؟',
                'a': 'نعم',
                'b': 'لا',
                'c': 'أحيانًا',
                'd': 'لا يهم',
                'correct': 'a',
                'explain': 'الخوف طبيعي.',
            },
            {
                'q': 'ما أول خطوة للتحدث؟',
                'a': 'تحدث مع نفسك بصوت عالٍ',
                'b': 'انتظر حتى تتقن',
                'c': 'لا تتحدث',
                'd': 'لا شيء',
                'correct': 'a',
                'explain': 'ابدأ بالتحدث مع نفسك.',
            },
            {
                'q': 'كيف تتغلب على الخوف من الأخطاء؟',
                'a': 'تتقبلها كجزء من التعلم',
                'b': 'تتوقف',
                'c': 'تستسلم',
                'd': 'لا شيء',
                'correct': 'a',
                'explain': 'الأخطاء جزء من التعلم.',
            },
            {
                'q': 'ماذا تفعل بصوتك؟',
                'a': 'تسجله وتستمع',
                'b': 'تخفيه',
                'c': 'لا شيء',
                'd': 'لا يهم',
                'correct': 'a',
                'explain': 'سجل صوتك واستمع.',
            },
            {
                'q': 'لماذا نحتاج شريك محادثة؟',
                'a': 'للتدرب على التحدث',
                'b': 'لا حاجة',
                'c': 'للتسلية',
                'd': 'لا شيء',
                'correct': 'a',
                'explain': 'للتدرب على التحدث.',
            },
        ],
    )
    print("    ✍️  Quiz added (5 questions)")

    # =========================================================
    # MODULE 3 — Resources and Studies
    # =========================================================
    m3 = Module.objects.create(
        course=course,
        title='الوحدة 3: الموارد والدراسات',
        description=(
            'كيف تتعلم أسرع، أدوات الذكاء الاصطناعي، المواقع، الكتب، والتطبيقات.'
        ),
        order=3,
        is_open=True,
        is_published=True,
    )
    print("✅ Module 3 created")

    # ---------- Lesson 9 ----------
    l9 = Lesson.objects.create(
        module=m3,
        title='الدرس 9: كيف تتعلم الإنجليزية أسرع (دراسات مثبتة)',
        description=(
            'نتعلم كيف نتعلم أسرع، مع أهم الدراسات المثبتة في التعلم، '
            'ونختبر الطالب على أفضل الموارد التي تناسبه.'
        ),
        order=1,
        video_url=LESSON_VIDEOS[9],
        content_html=(
            '<h2>التعلم الأسرع</h2>'
            '<h3>دراسات مثبتة:</h3>'
            '<ul>'
            '<li>التكرار المتباعد يضاعف الحفظ.</li>'
            '<li>الاستدعاء النشط (Active Recall) أفضل من إعادة القراءة.</li>'
            '<li>التعلم المختلط (Mixed Practice) أكثر فعالية.</li>'
            '<li>النوم الكافي يثبت التعلم.</li>'
            '</ul>'
            '<p><strong>اختبار:</strong> اكتشف نوع المورد الأنسب لك '
            '(AI، كتب، مواقع، تطبيقات).</p>'
        ),
        duration_minutes=13,
        is_open=True,
    )
    print("  📘 Lesson 9 created")

    _create_quiz(
        lesson=l9,
        quiz_title='اختبار 9: التعلم الأسرع',
        pass_percentage=70,
        questions=[
            {
                'q': 'ما الذي يضاعف الحفظ؟',
                'a': 'التكرار المتباعد',
                'b': 'النسخ',
                'c': 'القراءة مرة واحدة',
                'd': 'لا شيء',
                'correct': 'a',
                'explain': 'التكرار المتباعد يضاعف الحفظ.',
            },
            {
                'q': 'ما الأفضل من إعادة القراءة؟',
                'a': 'الاستدعاء النشط',
                'b': 'النسخ',
                'c': 'لا شيء',
                'd': 'النوم',
                'correct': 'a',
                'explain': 'الاستدعاء النشط أفضل.',
            },
            {
                'q': 'ماذا يفعل النوم الكافي؟',
                'a': 'يثبت التعلم',
                'b': 'يضعف التعلم',
                'c': 'لا يؤثر',
                'd': 'لا يهم',
                'correct': 'a',
                'explain': 'النوم يثبت التعلم.',
            },
            {
                'q': 'ما هو التعلم المختلط؟',
                'a': 'Mixed Practice',
                'b': 'النسخ',
                'c': 'لا شيء',
                'd': 'القراءة فقط',
                'correct': 'a',
                'explain': 'Mixed Practice.',
            },
            {
                'q': 'لماذا نختبر الطالب على الموارد؟',
                'a': 'لنجد الأنسب له',
                'b': 'للتسلية',
                'c': 'لا فائدة',
                'd': 'للنسخ',
                'correct': 'a',
                'explain': 'لنجد المورد الأنسب له.',
            },
        ],
    )
    print("    ✍️  Quiz added (5 questions)")

    # ---------- Lesson 10 ----------
    l10 = Lesson.objects.create(
        module=m3,
        title='الدرس 10: أدوات الذكاء الاصطناعي',
        description=(
            'تطبيق عملي كامل: كيف تستخدم الذكاء الاصطناعي لتسريع وتحسين '
            'تجربة تعلم الإنجليزية.'
        ),
        order=2,
        video_url=LESSON_VIDEOS[10],
        content_html=(
            '<h2>الذكاء الاصطناعي</h2>'
            '<p>AI يمكن أن يكون مساعدك الشخصي في التعلم.</p>'
            '<h3>استخدامات عملية:</h3>'
            '<ul>'
            '<li>شرح قواعد معقدة ببساطة.</li>'
            '<li>توليد تمارين مخصصة.</li>'
            '<li>تصحيح كتابتك.</li>'
            '<li>محادثة صوتية للتدرب على التحدث.</li>'
            '</ul>'
        ),
        duration_minutes=12,
        is_open=True,
    )
    print("  📘 Lesson 10 created")

    _create_quiz(
        lesson=l10,
        quiz_title='اختبار 10: الذكاء الاصطناعي',
        pass_percentage=70,
        questions=[
            {
                'q': 'كيف يساعد الذكاء الاصطناعي في التعلم؟',
                'a': 'يشرح ويولد تمارين ويصحح',
                'b': 'لا يساعد',
                'c': 'يضر',
                'd': 'لا شيء',
                'correct': 'a',
                'explain': 'AI يشرح ويولد تمارين ويصحح.',
            },
            {
                'q': 'هل يمكن استخدام AI للتدرب على التحدث؟',
                'a': 'نعم، بمحادثة صوتية',
                'b': 'لا',
                'c': 'أحيانًا',
                'd': 'لا يهم',
                'correct': 'a',
                'explain': 'نعم، بمحادثة صوتية.',
            },
            {
                'q': 'ماذا يفعل AI بكتابتك؟',
                'a': 'يصححها',
                'b': 'ينسخها',
                'c': 'يحذفها',
                'd': 'لا شيء',
                'correct': 'a',
                'explain': 'يصحح كتابتك.',
            },
            {
                'q': 'كيف يشرح AI القواعد؟',
                'a': 'ببساطة',
                'b': 'بصعوبة',
                'c': 'لا يشرح',
                'd': 'لا شيء',
                'correct': 'a',
                'explain': 'يشرحها ببساطة.',
            },
            {
                'q': 'ما أفضل استخدام لـ AI؟',
                'a': 'أداة مساعدة',
                'b': 'بديل كامل',
                'c': 'لا تستخدمه',
                'd': 'لا شيء',
                'correct': 'a',
                'explain': 'AI أداة مساعدة.',
            },
        ],
    )
    print("    ✍️  Quiz added (5 questions)")

    # ---------- Lesson 11 ----------
    l11 = Lesson.objects.create(
        module=m3,
        title='الدرس 11: المواقع — أفضل المواقع وأهميتها',
        description=(
            'نعرض أفضل المواقع لتعلم الإنجليزية، ونشرح ما هي المواقع أصلًا، '
            'ولماذا لا نبني لوحة تعلم خاصة بنا باستخدام AI.'
        ),
        order=3,
        video_url=LESSON_VIDEOS[11],
        content_html=(
            '<h2>المواقع</h2>'
            '<p>المواقع أدوات ممتازة إذا أحسنت استخدامها.</p>'
            '<h3>أفضل المواقع:</h3>'
            '<ul>'
            '<li>مواقع القواعد.</li>'
            '<li>مواقع المفردات.</li>'
            '<li>مواقع المحادثة.</li>'
            '<li>مواقع الاختبارات.</li>'
            '</ul>'
            '<p><strong>فكرة:</strong> لماذا لا تبني لوحة تعلم خاصة بك باستخدام AI؟</p>'
        ),
        duration_minutes=12,
        is_open=True,
    )
    print("  📘 Lesson 11 created")

    _create_quiz(
        lesson=l11,
        quiz_title='اختبار 11: المواقع',
        pass_percentage=70,
        questions=[
            {
                'q': 'ما أنواع المواقع المفيدة؟',
                'a': 'قواعد، مفردات، محادثة، اختبارات',
                'b': 'ألعاب فقط',
                'c': 'أخبار فقط',
                'd': 'لا شيء',
                'correct': 'a',
                'explain': 'قواعد، مفردات، محادثة، اختبارات.',
            },
            {
                'q': 'لماذا نبني لوحة تعلم خاصة؟',
                'a': 'لتناسب احتياجاتنا',
                'b': 'لا فائدة',
                'c': 'للتسلية',
                'd': 'لا شيء',
                'correct': 'a',
                'explain': 'لتناسب احتياجاتنا.',
            },
            {
                'q': 'بماذا نبني لوحة التعلم؟',
                'a': 'باستخدام AI',
                'b': 'باليوم',
                'c': 'لا نبنيها',
                'd': 'لا شيء',
                'correct': 'a',
                'explain': 'باستخدام AI.',
            },
            {
                'q': 'هل المواقع كافية وحدها؟',
                'a': 'لا، تحتاج تنويع',
                'b': 'نعم',
                'c': 'لا يهم',
                'd': 'لا شيء',
                'correct': 'a',
                'explain': 'تحتاج تنويع الموارد.',
            },
            {
                'q': 'كيف تستخدم المواقع بشكل أفضل؟',
                'a': 'بتحديد هدف واضح',
                'b': 'بدون هدف',
                'c': 'لا تستخدمها',
                'd': 'لا شيء',
                'correct': 'a',
                'explain': 'بتحديد هدف واضح.',
            },
        ],
    )
    print("    ✍️  Quiz added (5 questions)")

    # ---------- Lesson 12 ----------
    l12 = Lesson.objects.create(
        module=m3,
        title='الدرس 12: الكتب — القراءة والمذكرات',
        description=(
            'الجانب العملي للقراءة والكتب: كيف تصنع كتبك من مذكراتك، '
            'وكيف تطور مهارات التدوين باستخدام الكتب.'
        ),
        order=4,
        video_url=LESSON_VIDEOS[12],
        content_html=(
            '<h2>الكتب والتدوين</h2>'
            '<p>الكتب طريقة ممتعة لتعلم الإنجليزية.</p>'
            '<h3>أفكار:</h3>'
            '<ul>'
            '<li>اقرأ كتبًا تناسب مستواك.</li>'
            '<li>اصنع كتبك من مذكراتك.</li>'
            '<li>طور التدوين باستخدام الكتب.</li>'
            '</ul>'
        ),
        duration_minutes=11,
        is_open=True,
    )
    print("  📘 Lesson 12 created")

    _create_quiz(
        lesson=l12,
        quiz_title='اختبار 12: الكتب',
        pass_percentage=70,
        questions=[
            {
                'q': 'كيف تختار كتابًا؟',
                'a': 'يناسب مستواك',
                'b': 'صعبًا جدًا',
                'c': 'لا تقرأ',
                'd': 'لا شيء',
                'correct': 'a',
                'explain': 'اختر كتابًا يناسب مستواك.',
            },
            {
                'q': 'كيف تصنع كتبك؟',
                'a': 'من مذكراتك',
                'b': 'من الإنترنت',
                'c': 'لا تصنع',
                'd': 'لا شيء',
                'correct': 'a',
                'explain': 'من مذكراتك.',
            },
            {
                'q': 'ما فائدة الكتب؟',
                'a': 'ممتعة وتعلمك',
                'b': 'مضيعة وقت',
                'c': 'لا فائدة',
                'd': 'لا شيء',
                'correct': 'a',
                'explain': 'ممتعة وتعلمك.',
            },
            {
                'q': 'كيف تطور التدوين؟',
                'a': 'باستخدام الكتب',
                'b': 'لا تطوره',
                'c': 'بالتوقف',
                'd': 'لا شيء',
                'correct': 'a',
                'explain': 'باستخدام الكتب.',
            },
            {
                'q': 'هل الكتب وحدها كافية؟',
                'a': 'لا، تحتاج تنويع',
                'b': 'نعم',
                'c': 'لا يهم',
                'd': 'لا شيء',
                'correct': 'a',
                'explain': 'تحتاج تنويع الموارد.',
            },
        ],
    )
    print("    ✍️  Quiz added (5 questions)")

    # ---------- Lesson 13 ----------
    l13 = Lesson.objects.create(
        module=m3,
        title='الدرس 13: التطبيقات — أفضل التطبيقات وبناء تطبيقك',
        description=(
            'كيف تستخدم تطبيقات مثل Duolingo وiTalk وغيرها، وكيف تبني '
            'تطبيق تعلم خاص بك باستخدام AI — كل ذلك بشكل عملي.'
        ),
        order=5,
        video_url=LESSON_VIDEOS[13],
        content_html=(
            '<h2>التطبيقات</h2>'
            '<p>التطبيقات ممتازة للاستمرارية والمرح.</p>'
            '<h3>أفكار:</h3>'
            '<ul>'
            '<li>استخدم Duolingo وiTalk للتدريب اليومي.</li>'
            '<li>ابنِ تطبيق تعلم خاص بك باستخدام AI.</li>'
            '<li>لا تعتمد على تطبيق واحد.</li>'
            '</ul>'
        ),
        duration_minutes=12,
        is_open=True,
    )
    print("  📘 Lesson 13 created")

    _create_quiz(
        lesson=l13,
        quiz_title='اختبار 13: التطبيقات',
        pass_percentage=70,
        questions=[
            {
                'q': 'ما فائدة التطبيقات؟',
                'a': 'الاستمرارية والمرح',
                'b': 'لا فائدة',
                'c': 'مضيعة وقت',
                'd': 'لا شيء',
                'correct': 'a',
                'explain': 'الاستمرارية والمرح.',
            },
            {
                'q': 'كيف تبني تطبيقك الخاص؟',
                'a': 'باستخدام AI',
                'b': 'باليوم',
                'c': 'لا تبني',
                'd': 'لا شيء',
                'correct': 'a',
                'explain': 'باستخدام AI.',
            },
            {
                'q': 'هل تعتمد على تطبيق واحد؟',
                'a': 'لا، نوّع',
                'b': 'نعم',
                'c': 'لا يهم',
                'd': 'لا شيء',
                'correct': 'a',
                'explain': 'لا تعتمد على تطبيق واحد.',
            },
            {
                'q': 'ما أمثلة التطبيقات؟',
                'a': 'Duolingo وiTalk',
                'b': 'لا شيء',
                'c': 'ألعاب فقط',
                'd': 'لا شيء',
                'correct': 'a',
                'explain': 'Duolingo وiTalk.',
            },
            {
                'q': 'كيف تستخدم التطبيقات بشكل أفضل؟',
                'a': 'بشكل يومي',
                'b': 'مرة في الشهر',
                'c': 'لا تستخدمها',
                'd': 'لا شيء',
                'correct': 'a',
                'explain': 'بشكل يومي.',
            },
        ],
    )
    print("    ✍️  Quiz added (5 questions)")

    # =========================================================
    # MODULE 4 — The Plan
    # =========================================================
    m4 = Module.objects.create(
        course=course,
        title='الوحدة 4: الخطة',
        description=(
            'نربط كل ما تعلمناه، ثم نضع خطة سنة كاملة، كيف تلتزم، '
            'وأسئلة شائعة.'
        ),
        order=4,
        is_open=True,
        is_published=True,
    )
    print("✅ Module 4 created")

    # ---------- Lesson 14 ----------
    l14 = Lesson.objects.create(
        module=m4,
        title='الدرس 14: ربط النقاط — كل ما تعلمناه',
        description=(
            'نربط كل ما تعلمناه حتى الآن: المهارات، الأدوات، الموارد، '
            'وكيف ندمجها في خطة واحدة.'
        ),
        order=1,
        video_url=LESSON_VIDEOS[14],
        content_html=(
            '<h2>ربط النقاط</h2>'
            '<p>الآن نجمع كل شيء:</p>'
            '<ul>'
            '<li>الدوافع والأهداف.</li>'
            '<li>المهارات الأربع.</li>'
            '<li>الأدوات والموارد.</li>'
            '<li>إدارة الوقت.</li>'
            '</ul>'
            '<p>كلها ستدخل في الخطة النهائية.</p>'
        ),
        duration_minutes=10,
        is_open=True,
    )
    print("  📘 Lesson 14 created")

    _create_quiz(
        lesson=l14,
        quiz_title='اختبار 14: ربط النقاط',
        pass_percentage=70,
        questions=[
            {
                'q': 'ماذا نربط في هذا الدرس؟',
                'a': 'كل ما تعلمناه',
                'b': 'لا شيء',
                'c': 'الطبخ',
                'd': 'لا شيء',
                'correct': 'a',
                'explain': 'نربط كل ما تعلمناه.',
            },
            {
                'q': 'ما الذي يدخل في الخطة النهائية؟',
                'a': 'الدوافع، المهارات، الأدوات، الوقت',
                'b': 'لا شيء',
                'c': 'الألعاب',
                'd': 'لا شيء',
                'correct': 'a',
                'explain': 'كل ما تعلمناه.',
            },
            {
                'q': 'لماذا نربط النقاط؟',
                'a': 'لبناء خطة متكاملة',
                'b': 'للتسلية',
                'c': 'لا فائدة',
                'd': 'لا شيء',
                'correct': 'a',
                'explain': 'لبناء خطة متكاملة.',
            },
            {
                'q': 'هل إدارة الوقت جزء من الخطة؟',
                'a': 'نعم',
                'b': 'لا',
                'c': 'لا يهم',
                'd': 'لا شيء',
                'correct': 'a',
                'explain': 'نعم، إدارة الوقت جزء أساسي.',
            },
            {
                'q': 'ماذا بعد ربط النقاط؟',
                'a': 'الخطة السنوية',
                'b': 'التوقف',
                'c': 'لا شيء',
                'd': 'لا شيء',
                'correct': 'a',
                'explain': 'ننتقل للخطة السنوية.',
            },
        ],
    )
    print("    ✍️  Quiz added (5 questions)")

    # ---------- Lesson 15 ----------
    l15 = Lesson.objects.create(
        module=m4,
        title='الدرس 15: خطتك السنوية المخصصة',
        description=(
            'نضع خطة كاملة: يوم بيوم، شهر بشهر، سنة كاملة — مبنية على '
            'كل ما تعلمناه.'
        ),
        order=2,
        video_url=LESSON_VIDEOS[15],
        content_html=(
            '<h2>الخطة السنوية</h2>'
            '<p>خطة كاملة من 12 شهرًا:</p>'
            '<ul>'
            '<li>الشهر 1-3: الأساسيات والمهارات.</li>'
            '<li>الشهر 4-6: التعمق والتطبيق.</li>'
            '<li>الشهر 7-9: المشاريع والمحادثة.</li>'
            '<li>الشهر 10-12: الإتقان والمراجعة.</li>'
            '</ul>'
            '<p><strong>المفتاح:</strong> الالتزام اليومي.</p>'
        ),
        duration_minutes=18,
        is_open=True,
    )
    print("  📘 Lesson 15 created")

    _create_quiz(
        lesson=l15,
        quiz_title='اختبار 15: الخطة السنوية',
        pass_percentage=70,
        questions=[
            {
                'q': 'كم شهرًا في الخطة؟',
                'a': '12',
                'b': '6',
                'c': '3',
                'd': '1',
                'correct': 'a',
                'explain': '12 شهرًا.',
            },
            {
                'q': 'ماذا نفعل في الشهر 1-3؟',
                'a': 'الأساسيات والمهارات',
                'b': 'الإتقان',
                'c': 'لا شيء',
                'd': 'لا شيء',
                'correct': 'a',
                'explain': 'الأساسيات والمهارات.',
            },
            {
                'q': 'ما مفتاح الخطة؟',
                'a': 'الالتزام اليومي',
                'b': 'التوقف',
                'c': 'النسخ',
                'd': 'لا شيء',
                'correct': 'a',
                'explain': 'الالتزام اليومي.',
            },
            {
                'q': 'ماذا نفعل في الشهر 10-12؟',
                'a': 'الإتقان والمراجعة',
                'b': 'البداية',
                'c': 'لا شيء',
                'd': 'لا شيء',
                'correct': 'a',
                'explain': 'الإتقان والمراجعة.',
            },
            {
                'q': 'هل الخطة مخصصة؟',
                'a': 'نعم، مبنية على كل ما تعلمناه',
                'b': 'لا',
                'c': 'لا يهم',
                'd': 'لا شيء',
                'correct': 'a',
                'explain': 'نعم، مخصصة.',
            },
        ],
    )
    print("    ✍️  Quiz added (5 questions)")

    # ---------- Lesson 16 ----------
    l16 = Lesson.objects.create(
        module=m4,
        title='الدرس 16: كيف تلتزم ولا تتوقف',
        description=(
            'الآن لدينا الخطة — لكن ماذا لو شعرت بالملل؟ كيف تلتزم ولا '
            'تتوقف بعد أسبوعين؟ أهمية الاستمرارية وعدم الاستسلام.'
        ),
        order=3,
        video_url=LESSON_VIDEOS[16],
        content_html=(
            '<h2>الالتزام</h2>'
            '<p>الخطة سهلة — الالتزام هو التحدي.</p>'
            '<h3>استراتيجيات:</h3>'
            '<ul>'
            '<li>تذكر دافعك الأصلي.</li>'
            '<li>لا تكسر السلسلة.</li>'
            '<li>احتفل بالإنجازات الصغيرة.</li>'
            '<li>لا تقارن نفسك بالآخرين.</li>'
            '</ul>'
        ),
        duration_minutes=12,
        is_open=True,
    )
    print("  📘 Lesson 16 created")

    _create_quiz(
        lesson=l16,
        quiz_title='اختبار 16: الالتزام',
        pass_percentage=70,
        questions=[
            {
                'q': 'ما التحدي الأكبر؟',
                'a': 'الالتزام',
                'b': 'الخطة',
                'c': 'الأدوات',
                'd': 'لا شيء',
                'correct': 'a',
                'explain': 'الالتزام هو التحدي.',
            },
            {
                'q': 'ماذا تفعل عند الملل؟',
                'a': 'تذكر دافعك',
                'b': 'تتوقف',
                'c': 'تستسلم',
                'd': 'لا شيء',
                'correct': 'a',
                'explain': 'تذكر دافعك الأصلي.',
            },
            {
                'q': 'ما أهمية السلسلة؟',
                'a': 'لا تكسرها',
                'b': 'كسرها جيد',
                'c': 'لا تهم',
                'd': 'لا شيء',
                'correct': 'a',
                'explain': 'لا تكسر السلسلة.',
            },
            {
                'q': 'كيف تحتفل؟',
                'a': 'بالإنجازات الصغيرة',
                'b': 'لا تحتفل',
                'c': 'بالتوقف',
                'd': 'لا شيء',
                'correct': 'a',
                'explain': 'احتفل بالإنجازات الصغيرة.',
            },
            {
                'q': 'هل تقارن نفسك بالآخرين؟',
                'a': 'لا',
                'b': 'نعم',
                'c': 'أحيانًا',
                'd': 'لا يهم',
                'correct': 'a',
                'explain': 'لا تقارن نفسك بالآخرين.',
            },
        ],
    )
    print("    ✍️  Quiz added (5 questions)")

    # ---------- Lesson 17 ----------
    l17 = Lesson.objects.create(
        module=m4,
        title='الدرس 17: الأسئلة الشائعة — إجابات من المؤسس',
        description=(
            'نجيب على أكثر الأسئلة شيوعًا التي يطرحها المتعلمون، '
            'بإجابات من مؤسس منصة Re7la.'
        ),
        order=4,
        video_url=LESSON_VIDEOS[17],
        content_html=(
            '<h2>الأسئلة الشائعة</h2>'
            '<p>إجابات على أهم الأسئلة:</p>'
            '<ul>'
            '<li>هل يمكن تعلم الإنجليزية بدون معلم؟</li>'
            '<li>كم من الوقت أحتاج؟</li>'
            '<li>ما أفضل بداية؟</li>'
            '<li>كيف أتغلب على الخوف؟</li>'
            '</ul>'
        ),
        duration_minutes=14,
        is_open=True,
    )
    print("  📘 Lesson 17 created")

    _create_quiz(
        lesson=l17,
        quiz_title='اختبار 17: الأسئلة الشائعة',
        pass_percentage=70,
        questions=[
            {
                'q': 'من يجيب على الأسئلة؟',
                'a': 'المؤسس',
                'b': 'طالب',
                'c': 'لا أحد',
                'd': 'لا شيء',
                'correct': 'a',
                'explain': 'المؤسس.',
            },
            {
                'q': 'هل يمكن تعلم الإنجليزية بدون معلم؟',
                'a': 'نعم، بموارد مناسبة',
                'b': 'لا',
                'c': 'مستحيل',
                'd': 'لا شيء',
                'correct': 'a',
                'explain': 'نعم، بموارد مناسبة.',
            },
            {
                'q': 'كم من الوقت أحتاج؟',
                'a': 'يعتمد على هدفك',
                'b': 'دقيقة',
                'c': 'سنة فقط',
                'd': 'لا شيء',
                'correct': 'a',
                'explain': 'يعتمد على هدفك.',
            },
            {
                'q': 'كيف أتغلب على الخوف؟',
                'a': 'بالتدرب والتقبل',
                'b': 'بالتوقف',
                'c': 'لا شيء',
                'd': 'لا شيء',
                'correct': 'a',
                'explain': 'بالتدرب وتقبل الأخطاء.',
            },
            {
                'q': 'ما أفضل بداية؟',
                'a': 'تحديد الدافع والمستوى',
                'b': 'شراء كتب',
                'c': 'لا شيء',
                'd': 'لا شيء',
                'correct': 'a',
                'explain': 'تحديد الدافع والمستوى.',
            },
        ],
    )
    print("    ✍️  Quiz added (5 questions)")

    # =========================================================
    # MODULE 5 — What's Next & Conclusion
    # =========================================================
    m5 = Module.objects.create(
        course=course,
        title='الوحدة 5: ما بعد الدورة والختام',
        description=(
            'الأخطاء الشائعة، ما بعد الدورة، والختام.'
        ),
        order=5,
        is_open=True,
        is_published=True,
    )
    print("✅ Module 5 created")

    # ---------- Lesson 18 ----------
    l18 = Lesson.objects.create(
        module=m5,
        title='الدرس 18: أخطاء شائعة يجب تجنبها',
        description=(
            'أكثر الأخطاء الشائعة التي وقع فيها المؤسس نفسه عند تعلم '
            'الإنجليزية، وكيف تتجنبها.'
        ),
        order=1,
        video_url=LESSON_VIDEOS[18],
        content_html=(
            '<h2>أخطاء شائعة</h2>'
            '<ul>'
            '<li>البدء بدون هدف.</li>'
            '<li>الاعتماد على مورد واحد.</li>'
            '<li>الخوف من الأخطاء.</li>'
            '<li>عدم الالتزام.</li>'
            '<li>نسيان المراجعة.</li>'
            '</ul>'
        ),
        duration_minutes=10,
        is_open=True,
    )
    print("  📘 Lesson 18 created")

    _create_quiz(
        lesson=l18,
        quiz_title='اختبار 18: أخطاء شائعة',
        pass_percentage=70,
        questions=[
            {
                'q': 'ما خطأ شائع؟',
                'a': 'البدء بدون هدف',
                'b': 'الالتزام',
                'c': 'المراجعة',
                'd': 'لا شيء',
                'correct': 'a',
                'explain': 'البدء بدون هدف.',
            },
            {
                'q': 'هل الاعتماد على مورد واحد خطأ؟',
                'a': 'نعم',
                'b': 'لا',
                'c': 'لا يهم',
                'd': 'لا شيء',
                'correct': 'a',
                'explain': 'نعم، نوّع الموارد.',
            },
            {
                'q': 'الخوف من الأخطاء:',
                'a': 'يعيق التقدم',
                'b': 'مفيد',
                'c': 'لا يهم',
                'd': 'لا شيء',
                'correct': 'a',
                'explain': 'الخوف يعيق التقدم.',
            },
            {
                'q': 'عدم الالتزام يؤدي إلى:',
                'a': 'الفشل',
                'b': 'النجاح',
                'c': 'لا شيء',
                'd': 'لا شيء',
                'correct': 'a',
                'explain': 'عدم الالتزام يؤدي للفشل.',
            },
            {
                'q': 'نسيان المراجعة:',
                'a': 'خطأ',
                'b': 'صحيح',
                'c': 'لا يهم',
                'd': 'لا شيء',
                'correct': 'a',
                'explain': 'نسيان المراجعة خطأ.',
            },
        ],
    )
    print("    ✍️  Quiz added (5 questions)")

    # ---------- Lesson 19 ----------
    l19 = Lesson.objects.create(
        module=m5,
        title='الدرس 19: ما بعد الدورة والختام',
        description=(
            'نختتم الرحلة، نوضح ما بعد الدورة: ورّط نفسك — ابدأ والتزم. '
            'أعطيناك كل شيء، ويبقى عليك أنت أن تبدأ.'
        ),
        order=2,
        video_url=LESSON_VIDEOS[19],
        content_html=(
            '<h2>الختام</h2>'
            '<p>أعطيناك كل شيء: المهارات، الأدوات، الموارد، الخطة.</p>'
            '<h3>ما بعد الدورة:</h3>'
            '<ul>'
            '<li>ورّط نفسك — ابدأ.</li>'
            '<li>التزم بالخطة.</li>'
            '<li>لا تتوقف.</li>'
            '</ul>'
            '<p><strong>الرسالة الأخيرة:</strong> نحن نعمل عملنا ونتوكل على الله. '
            'الباقي عليك: ابدأ والتزم.</p>'
        ),
        duration_minutes=10,
        is_open=True,
    )
    print("  📘 Lesson 19 created")

    _create_quiz(
        lesson=l19,
        quiz_title='اختبار 19: الختام',
        pass_percentage=70,
        questions=[
            {
                'q': 'ماذا أعطيناك في الدورة؟',
                'a': 'كل شيء: مهارات، أدوات، خطة',
                'b': 'لا شيء',
                'c': 'كتب فقط',
                'd': 'لا شيء',
                'correct': 'a',
                'explain': 'أعطيناك كل شيء.',
            },
            {
                'q': 'ما المطلوب منك بعد الدورة؟',
                'a': 'أن تبدأ وتلتزم',
                'b': 'أن تتوقف',
                'c': 'لا شيء',
                'd': 'لا شيء',
                'correct': 'a',
                'explain': 'ابدأ والتزم.',
            },
            {
                'q': 'ما معنى "ورّط نفسك"؟',
                'a': 'ابدأ فورًا',
                'b': 'انتظر',
                'c': 'لا تبدأ',
                'd': 'لا شيء',
                'correct': 'a',
                'explain': 'ابدأ فورًا.',
            },
            {
                'q': 'ما الرسالة الأخيرة؟',
                'a': 'نعمل عملنا ونتوكل على الله',
                'b': 'الطلاقة مضمونة',
                'c': 'لا حاجة للعمل',
                'd': 'لا شيء',
                'correct': 'a',
                'explain': 'نعمل عملنا ونتوكل على الله.',
            },
            {
                'q': 'ماذا بعد الختام؟',
                'a': 'التطبيق والالتزام',
                'b': 'التوقف',
                'c': 'لا شيء',
                'd': 'لا شيء',
                'correct': 'a',
                'explain': 'التطبيق والالتزام.',
            },
        ],
    )
    print("    ✍️  Quiz added (5 questions)")

    # =========================================================
    # SUMMARY
    # =========================================================
    total_modules = course.modules.count()
    total_lessons = Lesson.objects.filter(module__course=course).count()
    total_quizzes = LessonQuiz.objects.filter(lesson__module__course=course).count()
    total_questions = QuizQuestion.objects.filter(
        quiz__lesson__module__course=course
    ).count()

    print("")
    print("=" * 60)
    print("📊 Seed Summary")
    print("=" * 60)
    print(f"  📚 Course: {course.title}")
    print(f"  📦 Modules: {total_modules}")
    print(f"  📘 Lessons: {total_lessons}")
    print(f"  ✍️  Quizzes: {total_quizzes}")
    print(f"  ❓ Questions: {total_questions}")
    print("=" * 60)
    print("🎉 English Learning Masterclass course seeded successfully!")
    print("")


if __name__ == '__main__':
    build_course()