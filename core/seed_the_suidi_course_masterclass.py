# core/seed_c_programming_masterclass.py
"""
Seed: C Programming Language Masterclass (Temhidi Platform)
- Course: C Programming Language Masterclass (Hassaniya + French)
- 4 Modules
- 14 Lessons (with real Google Drive video links)
- 14 Quizzes (one per lesson, questions in French, 4-5 questions each)
- Real, logical quiz questions
- Lessons in Hassaniya, Quizzes in French
- Price: 300 MRU (was 500 MRU)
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

COURSE_SLUG = 'c-programming-masterclass-hassaniya'

COURSE_THUMBNAIL = (
    'https://res.cloudinary.com/dobbzalqp/image/upload/v1798223484/sfqequrupbrnwzgyvccr.png'
)

LESSON_THUMBNAIL = (
    'https://res.cloudinary.com/dobbzalqp/image/upload/v1798223484/sfqequrupbrnwzgyvccr.png'
)

# Video links — exactly as provided (14 lessons)
LESSON_VIDEOS = {
    1:  'https://drive.google.com/file/d/1cjfpPrFJ7IZyrT188TS83LacaM50BxLI/view?usp=drive_link',
    2:  'https://drive.google.com/file/d/1D9sc1e8q7jqQKGzFvIycJcAtRij5-Ua4/view?usp=drive_link',
    3:  'https://drive.google.com/file/d/19cVWSsyOjRGSmM2jmiLfX_K8bl2XfxKx/view?usp=drive_link',
    4:  'https://drive.google.com/file/d/1gZByhIeecCBQHH8cUUPCTwJ2IV_-6r6y/view?usp=drive_link',
    5:  'https://drive.google.com/file/d/1boMmcnivT2FCKv83V2SHMnEHvKuoXdtr/view?usp=drive_link',
    6:  'https://drive.google.com/file/d/1R_tpJdfENxHvveo_Joe-nNGBgi7tMQ41/view?usp=drive_link',
    7:  'https://drive.google.com/file/d/1ir4iyjte1fABIQDQUOpFVL2dsNKPQdix/view?usp=drive_link',
    8:  'https://drive.google.com/file/d/1ELNFjYMQExwEPUoZpsKPLURvFQMFYMbL/view?usp=drive_link',
    9:  'https://drive.google.com/file/d/1R4cH1bY5ZLI71TUmjMd3OR14BXJcKppB/view?usp=drive_link',
    10: 'https://drive.google.com/file/d/1R4cH1bY5ZLI71TUmjMd3OR14BXJcKppB/view?usp=drive_link',
    11: 'https://drive.google.com/file/d/1R4cH1bY5ZLI71TUmjMd3OR14BXJcKppB/view?usp=drive_link',
    12: 'https://drive.google.com/file/d/1R4cH1bY5ZLI71TUmjMd3OR14BXJcKppB/view?usp=drive_link',
    13: 'https://drive.google.com/file/d/1R4cH1bY5ZLI71TUmjMd3OR14BXJcKppB/view?usp=drive_link',
    14: 'https://drive.google.com/file/d/1R4cH1bY5ZLI71TUmjMd3OR14BXJcKppB/view?usp=drive_link',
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
    print("🌱 Seeding: C Programming Language Masterclass (Temhidi)")
    print("=" * 60)

    _clear_existing()

    # ---------- COURSE ----------
    course = Course.objects.create(
        title='الماستر كلاس الشامل في لغة C',
        slug=COURSE_SLUG,
        short_description=(
            'دورة شاملة في لغة C بالحسانية — من الصفر إلى الاحتراف، '
            'مع تمارين ومشروع عملي كامل.'
        ),
        full_description=(
            "هذه الدورة هي الماستر كلاس الشامل في لغة C (C Programming Language) "
            "مقدمة بالحسانية. ستتعلم فيها:\n\n"
            "• مقدمة في الخوارزميات ولغات البرمجة.\n"
            "• ما هي لغة C ولماذا نتعلمها.\n"
            "• أساسيات لغة C: المتغيرات، الأنواع، العمليات.\n"
            "• الهياكل الشرطية (if, else, switch).\n"
            "• الحلقات التكرارية (for, while, do-while).\n"
            "• الجداول (Arrays) والمصفوفات.\n"
            "• الدوال (Functions) والإجراءات.\n"
            "• لغة C المتقدمة: المؤشرات (Pointers)، الهياكل (Structs)، الملفات.\n"
            "• سلسلتان من التمارين العملية.\n"
            "• مشروع عملي كامل + حل المشروع خطوة بخطوة.\n"
            "• نصائح وأخطاء يجب تجنبها.\n\n"
            "الدورة مبنية على مبدأ: نحن نعمل عملنا ونتوكل على الله — "
            "نعطيك كل شيء، ويبقى عليك أنت أن تبدأ وتلتزم."
        ),
        thumbnail_url=COURSE_THUMBNAIL,
        intro_video_url='',
        price=Decimal('300.00'),
        old_price=Decimal('500.00'),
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
            'مرحبًا بك في الدورة، ثم مقدمة في الخوارزميات ولغات البرمجة، '
            'ثم ما هي لغة C ولماذا نتعلمها.'
        ),
        order=1,
        is_open=True,
        is_published=True,
    )
    print("✅ Module 1 created")

    # ---------- Lesson 1 ----------
    l1 = Lesson.objects.create(
        module=m1,
        title='الدرس 1: مقدمة — ما هي هذه الدورة وما ستدرسه',
        description=(
            'نرحب بك في الدورة، نوضح ما ستدرسه فيها، ثم نبدأ بالأساسيات.'
        ),
        order=1,
        video_url=LESSON_VIDEOS[1],
        content_html=(
            '<h2>مرحبًا بك في الماستر كلاس</h2>'
            '<p>هذه الدورة هي <strong>الماستر كلاس الشامل في لغة C</strong>. '
            'سنبني معًا أساسًا صحيحًا من الصفر.</p>'
            '<h3>هيكل الدورة:</h3>'
            '<ul>'
            '<li>الوحدة 1: مقدمة — الخوارزميات ولغات البرمجة، ما هي لغة C.</li>'
            '<li>الوحدة 2: أساسيات لغة C — من الصفر إلى الاحتراف.</li>'
            '<li>الوحدة 3: تمارين عملية — سلسلتان من التمارين.</li>'
            '<li>الوحدة 4: المشروع العملي — مشروع كامل + حله خطوة بخطوة.</li>'
            '</ul>'
            '<h3>ماذا ستتعلم؟</h3>'
            '<ul>'
            '<li>كيف تفكر كمبرمج.</li>'
            '<li>أساسيات لغة C: المتغيرات، الشروط، الحلقات، الجداول، الدوال.</li>'
            '<li>المفاهيم المتقدمة: المؤشرات، الهياكل، الملفات.</li>'
            '<li>كيف تنجز مشروعًا عمليًا كاملًا.</li>'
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
        quiz_title='Quiz 1: Introduction',
        pass_percentage=70,
        questions=[
            {
                'q': 'Quel est le sujet principal de ce cours ?',
                'a': 'La programmation en langage C',
                'b': 'Le design graphique',
                'c': 'La cuisine',
                'd': 'La musique',
                'correct': 'a',
                'explain': 'Le cours porte sur la programmation en langage C.',
            },
            {
                'q': 'Combien de modules contient ce cours ?',
                'a': '2',
                'b': '3',
                'c': '4',
                'd': '10',
                'correct': 'c',
                'explain': 'Le cours contient 4 modules.',
            },
            {
                'q': 'Que study-t-on dans ce cours ?',
                'a': 'Les bases de la programmation en C',
                'b': 'Le dessin',
                'c': 'La musique',
                'd': 'Le sport',
                'correct': 'a',
                'explain': 'On étudie les bases de la programmation en C.',
            },
            {
                'q': 'Quel est le principe de base du cours ?',
                'a': 'Nous faisons notre travail et nous confions à Allah',
                'b': 'La réussite est garantie',
                'c': 'Aucun effort nécessaire',
                'd': 'Tout est facile',
                'correct': 'a',
                'explain': 'Le principe est : nous faisons notre travail et nous confions à Allah.',
            },
        ],
    )
    print("    ✍️  Quiz added (4 questions)")

    # ---------- Lesson 2 ----------
    l2 = Lesson.objects.create(
        module=m1,
        title='الدرس 2: ما هي الخوارزميات ولغات البرمجة',
        description=(
            'نشرح ما هي الخوارزمية (Algorithme)، وما هي لغة البرمجة، '
            'والفرق بينهما، مع أمثلة بسيطة.'
        ),
        order=2,
        video_url=LESSON_VIDEOS[2],
        content_html=(
            '<h2>ما هي الخوارزميات ولغات البرمجة؟</h2>'
            '<h3>الخوارزمية (Algorithme):</h3>'
            '<p>الخوارزمية هي مجموعة خطوات منطقية متسلسلة لحل مشكلة معينة. '
            'مثل وصفة الطبخ — خطوات واضحة تؤدي إلى نتيجة.</p>'
            '<h3>لغة البرمجة (Langage de programmation):</h3>'
            '<p>هي لغة تفهمها الآلة (بعد الترجمة) وتكتب بها الخوارزمية. '
            'مثل: C, Python, Java, etc.</p>'
            '<h3>الفرق:</h3>'
            '<ul>'
            '<li><strong>الخوارزمية:</strong> الفكرة — كيف تحل المشكلة.</li>'
            '<li><strong>لغة البرمجة:</strong> الأداة — كيف تكتب الحل.</li>'
            '</ul>'
            '<p><strong>مثال:</strong> لتحضير قهوة: الخوارزمية هي الخطوات، '
            'ولغة البرمجة هي الطريقة التي تكتب بها هذه الخطوات.</p>'
        ),
        duration_minutes=12,
        is_open=True,
    )
    print("  📘 Lesson 2 created")

    _create_quiz(
        lesson=l2,
        quiz_title='Quiz 2: Algorithmes et langages de programmation',
        pass_percentage=70,
        questions=[
            {
                'q': 'Qu\'est-ce qu\'un algorithme ?',
                'a': 'Une suite d\'étapes logiques pour résoudre un problème',
                'b': 'Un langage de programmation',
                'c': 'Un ordinateur',
                'd': 'Un logiciel',
                'correct': 'a',
                'explain': 'Un algorithme est une suite d\'étapes logiques.',
            },
            {
                'q': 'Qu\'est-ce qu\'un langage de programmation ?',
                'a': 'Un langage pour écrire des algorithmes',
                'b': 'Un algorithme',
                'c': 'Un ordinateur',
                'd': 'Un écran',
                'correct': 'a',
                'explain': 'Un langage de programmation sert à écrire des algorithmes.',
            },
            {
                'q': 'Quelle est la différence entre algorithme et langage de programmation ?',
                'a': 'L\'algorithme est l\'idée, le langage est l\'outil',
                'b': 'Ils sont identiques',
                'c': 'Aucune différence',
                'd': 'Le langage est l\'idée',
                'correct': 'a',
                'explain': 'L\'algorithme est l\'idée, le langage est l\'outil.',
            },
            {
                'q': 'Quel est un exemple de langage de programmation ?',
                'a': 'C',
                'b': 'Windows',
                'c': 'Google',
                'd': 'Facebook',
                'correct': 'a',
                'explain': 'C est un langage de programmation.',
            },
        ],
    )
    print("    ✍️  Quiz added (4 questions)")

    # ---------- Lesson 3 ----------
    l3 = Lesson.objects.create(
        module=m1,
        title='الدرس 3: ما هي لغة C ولماذا نتعلمها',
        description=(
            'نشرح ما هي لغة C، تاريخها، لماذا هي مهمة، '
            'وأين تُستخدم في العالم الحقيقي.'
        ),
        order=3,
        video_url=LESSON_VIDEOS[3],
        content_html=(
            '<h2>ما هي لغة C؟</h2>'
            '<p>لغة C هي لغة برمجة عامة، قوية، وسريعة. '
            'طورها Dennis Ritchie في السبعينيات.</p>'
            '<h3>لماذا نتعلم C؟</h3>'
            '<ul>'
            '<li>هي أساس الكثير من اللغات الحديثة (C++, Java, Python...).</li>'
            '<li>سريعة وقريبة من الآلة.</li>'
            '<li>تُستخدم في أنظمة التشغيل (Linux, Windows).</li>'
            '<li>تُستخدم في الأنظمة المدمجة (Embedded Systems).</li>'
            '<li>تُستخدم في الألعاب والمتصفحات.</li>'
            '</ul>'
            '<h3>أين تُستخدم؟</h3>'
            '<ul>'
            '<li>أنظمة التشغيل.</li>'
            '<li>المترجمات (Compilers).</li>'
            '<li>قواعد البيانات.</li>'
            '<li>الألعاب.</li>'
            '</ul>'
        ),
        duration_minutes=12,
        is_open=True,
    )
    print("  📘 Lesson 3 created")

    _create_quiz(
        lesson=l3,
        quiz_title='Quiz 3: Le langage C',
        pass_percentage=70,
        questions=[
            {
                'q': 'Qu\'est-ce que le langage C ?',
                'a': 'Un langage de programmation général et puissant',
                'b': 'Un système d\'exploitation',
                'c': 'Un logiciel de design',
                'd': 'Un navigateur',
                'correct': 'a',
                'explain': 'C est un langage de programmation général et puissant.',
            },
            {
                'q': 'Qui a développé le langage C ?',
                'a': 'Dennis Ritchie',
                'b': 'Bill Gates',
                'c': 'Steve Jobs',
                'd': 'Mark Zuckerberg',
                'correct': 'a',
                'explain': 'Dennis Ritchie a développé le langage C.',
            },
            {
                'q': 'Pourquoi apprendre le langage C ?',
                'a': 'Il est la base de beaucoup de langages modernes',
                'b': 'Il est inutile',
                'c': 'Il est trop difficile',
                'd': 'Il n\'est pas utilisé',
                'correct': 'a',
                'explain': 'C est la base de beaucoup de langages modernes.',
            },
            {
                'q': 'Où le langage C est-il utilisé ?',
                'a': 'Systèmes d\'exploitation, compilateurs, jeux',
                'b': 'Uniquement dans la cuisine',
                'c': 'Uniquement dans le sport',
                'd': 'Nulle part',
                'correct': 'a',
                'explain': 'C est utilisé dans les systèmes d\'exploitation, compilateurs, jeux.',
            },
        ],
    )
    print("    ✍️  Quiz added (4 questions)")

    # =========================================================
    # MODULE 2 — C Basics
    # =========================================================
    m2 = Module.objects.create(
        course=course,
        title='الوحدة 2: أساسيات لغة C',
        description=(
            'دخول عميق في لغة C: المتغيرات، العمليات، الشروط، الحلقات، '
            'الجداول، الدوال، والمفاهيم المتقدمة.'
        ),
        order=2,
        is_open=True,
        is_published=True,
    )
    print("✅ Module 2 created")

    # ---------- Lesson 4 ----------
    l4 = Lesson.objects.create(
        module=m2,
        title='الدرس 4: دخول عميق في لغة C — المتغيرات والأنواع',
        description=(
            'نشرح بنية برنامج C، المتغيرات (Variables)، الأنواع (Types)، '
            'والطباعة (printf) والقراءة (scanf).'
        ),
        order=1,
        video_url=LESSON_VIDEOS[4],
        content_html=(
            '<h2>دخول عميق في لغة C</h2>'
            '<h3>بنية برنامج C:</h3>'
            '<pre><code>#include &lt;stdio.h&gt;\n\nint main() {\n    printf("Hello, World!\\n");\n    return 0;\n}</code></pre>'
            '<h3>المتغيرات (Variables):</h3>'
            '<p>المتغير هو مكان في الذاكرة لتخزين قيمة.</p>'
            '<pre><code>int age = 20;\nfloat price = 9.99;\nchar letter = \'A\';</code></pre>'
            '<h3>الأنواع الأساسية:</h3>'
            '<ul>'
            '<li><strong>int:</strong> أعداد صحيحة.</li>'
            '<li><strong>float:</strong> أعداد عشرية.</li>'
            '<li><strong>char:</strong> حرف واحد.</li>'
            '<li><strong>double:</strong> عدد عشري بدقة أعلى.</li>'
            '</ul>'
            '<h3>الطباعة والقراءة:</h3>'
            '<pre><code>printf("Age: %d\\n", age);\nscanf("%d", &amp;age);</code></pre>'
        ),
        duration_minutes=15,
        is_open=True,
    )
    print("  📘 Lesson 4 created")

    _create_quiz(
        lesson=l4,
        quiz_title='Quiz 4: Bases du langage C',
        pass_percentage=70,
        questions=[
            {
                'q': 'Quelle est la fonction principale d\'un programme C ?',
                'a': 'main()',
                'b': 'printf()',
                'c': 'scanf()',
                'd': 'return()',
                'correct': 'a',
                'explain': 'La fonction principale est main().',
            },
            {
                'q': 'Quel type utiliser pour un nombre entier ?',
                'a': 'int',
                'b': 'float',
                'c': 'char',
                'd': 'double',
                'correct': 'a',
                'explain': 'int est utilisé pour les nombres entiers.',
            },
            {
                'q': 'Quel type utiliser pour un caractère ?',
                'a': 'char',
                'b': 'int',
                'c': 'float',
                'd': 'double',
                'correct': 'a',
                'explain': 'char est utilisé pour un caractère.',
            },
            {
                'q': 'Que fait printf() ?',
                'a': 'Affiche du texte à l\'écran',
                'b': 'Lit une entrée',
                'c': 'Calcule une somme',
                'd': 'Stocke une variable',
                'correct': 'a',
                'explain': 'printf() affiche du texte à l\'écran.',
            },
            {
                'q': 'Que fait scanf() ?',
                'a': 'Lit une entrée de l\'utilisateur',
                'b': 'Affiche du texte',
                'c': 'Calcule une somme',
                'd': 'Stocke une variable',
                'correct': 'a',
                'explain': 'scanf() lit une entrée de l\'utilisateur.',
            },
        ],
    )
    print("    ✍️  Quiz added (5 questions)")

    # ---------- Lesson 5 ----------
    l5 = Lesson.objects.create(
        module=m2,
        title='الدرس 5: العمليات (Operations)',
        description=(
            'نشرح العمليات الحسابية، المنطقية، والمقارنة في لغة C.'
        ),
        order=2,
        video_url=LESSON_VIDEOS[5],
        content_html=(
            '<h2>العمليات في لغة C</h2>'
            '<h3>العمليات الحسابية:</h3>'
            '<ul>'
            '<li><strong>+ :</strong> الجمع</li>'
            '<li><strong>- :</strong> الطرح</li>'
            '<li><strong>* :</strong> الضرب</li>'
            '<li><strong>/ :</strong> القسمة</li>'
            '<li><strong>% :</strong> باقي القسمة (Modulo)</li>'
            '</ul>'
            '<h3>عمليات المقارنة:</h3>'
            '<ul>'
            '<li><strong>== :</strong> يساوي</li>'
            '<li><strong>!= :</strong> لا يساوي</li>'
            '<li><strong>&gt; :</strong> أكبر من</li>'
            '<li><strong>&lt; :</strong> أصغر من</li>'
            '<li><strong>&gt;= :</strong> أكبر أو يساوي</li>'
            '<li><strong>&lt;= :</strong> أصغر أو يساوي</li>'
            '</ul>'
            '<h3>العمليات المنطقية:</h3>'
            '<ul>'
            '<li><strong>&amp;&amp; :</strong> AND (و)</li>'
            '<li><strong>|| :</strong> OR (أو)</li>'
            '<li><strong>! :</strong> NOT (ليس)</li>'
            '</ul>'
            '<pre><code>int a = 10, b = 3;\nprintf("%d\\n", a + b); // 13\nprintf("%d\\n", a % b); // 1</code></pre>'
        ),
        duration_minutes=13,
        is_open=True,
    )
    print("  📘 Lesson 5 created")

    _create_quiz(
        lesson=l5,
        quiz_title='Quiz 5: Opérations en C',
        pass_percentage=70,
        questions=[
            {
                'q': 'Quel opérateur donne le reste d\'une division ?',
                'a': '%',
                'b': '/',
                'c': '*',
                'd': '+',
                'correct': 'a',
                'explain': 'L\'opérateur % donne le reste de la division.',
            },
            {
                'q': 'Quel opérateur teste l\'égalité ?',
                'a': '==',
                'b': '=',
                'c': '!=',
                'd': '>',
                'correct': 'a',
                'explain': '== teste l\'égalité.',
            },
            {
                'q': 'Quel opérateur logique représente AND ?',
                'a': '&&',
                'b': '||',
                'c': '!',
                'd': '&',
                'correct': 'a',
                'explain': '&& représente AND.',
            },
            {
                'q': 'Quel opérateur logique représente OR ?',
                'a': '||',
                'b': '&&',
                'c': '!',
                'd': '|',
                'correct': 'a',
                'explain': '|| représente OR.',
            },
            {
                'q': 'Que vaut 10 % 3 ?',
                'a': '1',
                'b': '3',
                'c': '0',
                'd': '10',
                'correct': 'a',
                'explain': '10 % 3 = 1 (reste de la division).',
            },
        ],
    )
    print("    ✍️  Quiz added (5 questions)")

    # ---------- Lesson 6 ----------
    l6 = Lesson.objects.create(
        module=m2,
        title='الدرس 6: الهياكل الشرطية (Structures Conditionnelles)',
        description=(
            'نشرح if، else، else if، و switch — مع أمثلة عملية.'
        ),
        order=3,
        video_url=LESSON_VIDEOS[6],
        content_html=(
            '<h2>الهياكل الشرطية</h2>'
            '<h3>if / else:</h3>'
            '<pre><code>if (age &gt;= 18) {\n    printf("Adulte\\n");\n} else {\n    printf("Mineur\\n");\n}</code></pre>'
            '<h3>else if:</h3>'
            '<pre><code>if (note &gt;= 90) {\n    printf("A\\n");\n} else if (note &gt;= 80) {\n    printf("B\\n");\n} else {\n    printf("C\\n");\n}</code></pre>'
            '<h3>switch:</h3>'
            '<pre><code>switch (choix) {\n    case 1: printf("Option 1\\n"); break;\n    case 2: printf("Option 2\\n"); break;\n    default: printf("Invalide\\n");\n}</code></pre>'
        ),
        duration_minutes=14,
        is_open=True,
    )
    print("  📘 Lesson 6 created")

    _create_quiz(
        lesson=l6,
        quiz_title='Quiz 6: Structures conditionnelles',
        pass_percentage=70,
        questions=[
            {
                'q': 'Quelle structure utilise-t-on pour tester une condition ?',
                'a': 'if',
                'b': 'for',
                'c': 'while',
                'd': 'switch',
                'correct': 'a',
                'explain': 'if est utilisé pour tester une condition.',
            },
            {
                'q': 'Que fait le mot-clé else ?',
                'a': 'Exécute un bloc si la condition est fausse',
                'b': 'Répète une instruction',
                'c': 'Déclare une variable',
                'd': 'Arrête le programme',
                'correct': 'a',
                'explain': 'else exécute un bloc si la condition est fausse.',
            },
            {
                'q': 'Quelle structure est utilisée pour plusieurs cas ?',
                'a': 'switch',
                'b': 'if',
                'c': 'for',
                'd': 'while',
                'correct': 'a',
                'explain': 'switch est utilisé pour plusieurs cas.',
            },
            {
                'q': 'Que fait break dans un switch ?',
                'a': 'Sort du switch',
                'b': 'Répète le cas',
                'c': 'Déclare une variable',
                'd': 'Arrête le programme',
                'correct': 'a',
                'explain': 'break sort du switch.',
            },
            {
                'q': 'Que fait default dans un switch ?',
                'a': 'Exécute un bloc si aucun cas ne correspond',
                'b': 'Répète le switch',
                'c': 'Déclare une variable',
                'd': 'Arrête le programme',
                'correct': 'a',
                'explain': 'default exécute un bloc si aucun cas ne correspond.',
            },
        ],
    )
    print("    ✍️  Quiz added (5 questions)")

    # ---------- Lesson 7 ----------
    l7 = Lesson.objects.create(
        module=m2,
        title='الدرس 7: الحلقات التكرارية (Iterations)',
        description=(
            'نشرح for، while، do-while — مع أمثلة عملية.'
        ),
        order=4,
        video_url=LESSON_VIDEOS[7],
        content_html=(
            '<h2>الحلقات التكرارية</h2>'
            '<h3>for:</h3>'
            '<pre><code>for (int i = 0; i &lt; 5; i++) {\n    printf("%d\\n", i);\n}</code></pre>'
            '<h3>while:</h3>'
            '<pre><code>int i = 0;\nwhile (i &lt; 5) {\n    printf("%d\\n", i);\n    i++;\n}</code></pre>'
            '<h3>do-while:</h3>'
            '<pre><code>int i = 0;\ndo {\n    printf("%d\\n", i);\n    i++;\n} while (i &lt; 5);</code></pre>'
            '<h3>الفرق:</h3>'
            '<ul>'
            '<li><strong>for:</strong> عندما تعرف عدد التكرارات.</li>'
            '<li><strong>while:</strong> عندما لا تعرف عدد التكرارات.</li>'
            '<li><strong>do-while:</strong> ينفذ مرة واحدة على الأقل.</li>'
            '</ul>'
        ),
        duration_minutes=14,
        is_open=True,
    )
    print("  📘 Lesson 7 created")

    _create_quiz(
        lesson=l7,
        quiz_title='Quiz 7: Itérations',
        pass_percentage=70,
        questions=[
            {
                'q': 'Quelle boucle utilise-t-on quand on connaît le nombre d\'itérations ?',
                'a': 'for',
                'b': 'while',
                'c': 'do-while',
                'd': 'if',
                'correct': 'a',
                'explain': 'for est utilisé quand on connaît le nombre d\'itérations.',
            },
            {
                'q': 'Quelle boucle s\'exécute au moins une fois ?',
                'a': 'do-while',
                'b': 'for',
                'c': 'while',
                'd': 'if',
                'correct': 'a',
                'explain': 'do-while s\'exécute au moins une fois.',
            },
            {
                'q': 'Que fait i++ ?',
                'a': 'Incrémente i de 1',
                'b': 'Décrémente i de 1',
                'c': 'Multiplie i par 2',
                'd': 'Divise i par 2',
                'correct': 'a',
                'explain': 'i++ incrémente i de 1.',
            },
            {
                'q': 'Quelle boucle utilise-t-on quand on ne connaît pas le nombre d\'itérations ?',
                'a': 'while',
                'b': 'for',
                'c': 'do-while',
                'd': 'switch',
                'correct': 'a',
                'explain': 'while est utilisé quand on ne connaît pas le nombre d\'itérations.',
            },
            {
                'q': 'Que fait la condition i < 5 dans une boucle ?',
                'a': 'La boucle continue tant que i est inférieur à 5',
                'b': 'La boucle s\'arrête quand i est inférieur à 5',
                'c': 'La boucle ne s\'exécute jamais',
                'd': 'La boucle s\'exécute une seule fois',
                'correct': 'a',
                'explain': 'La boucle continue tant que i est inférieur à 5.',
            },
        ],
    )
    print("    ✍️  Quiz added (5 questions)")

    # ---------- Lesson 8 ----------
    l8 = Lesson.objects.create(
        module=m2,
        title='الدرس 8: الجداول (Tables / Arrays)',
        description=(
            'نشرح الجداول (Arrays) في لغة C: التعريف، الاستخدام، '
            'والمرور عليها بالحلقات.'
        ),
        order=5,
        video_url=LESSON_VIDEOS[8],
        content_html=(
            '<h2>الجداول (Arrays)</h2>'
            '<p>الجدول هو مجموعة من العناصر من نفس النوع، مخزنة بشكل متتالي في الذاكرة.</p>'
            '<h3>التعريف:</h3>'
            '<pre><code>int notes[5]; // جدول من 5 أعداد صحيحة</code></pre>'
            '<h3>التهيئة:</h3>'
            '<pre><code>int notes[5] = {10, 15, 12, 8, 20};</code></pre>'
            '<h3>الوصول إلى العناصر:</h3>'
            '<pre><code>printf("%d\\n", notes[0]); // 10\nnotes[2] = 18; // تعديل العنصر الثالث</code></pre>'
            '<h3>المرور على الجدول:</h3>'
            '<pre><code>for (int i = 0; i &lt; 5; i++) {\n    printf("%d\\n", notes[i]);\n}</code></pre>'
        ),
        duration_minutes=13,
        is_open=True,
    )
    print("  📘 Lesson 8 created")

    _create_quiz(
        lesson=l8,
        quiz_title='Quiz 8: Tableaux',
        pass_percentage=70,
        questions=[
            {
                'q': 'Qu\'est-ce qu\'un tableau (array) ?',
                'a': 'Une collection d\'éléments du même type',
                'b': 'Une variable simple',
                'c': 'Une fonction',
                'd': 'Un opérateur',
                'correct': 'a',
                'explain': 'Un tableau est une collection d\'éléments du même type.',
            },
            {
                'q': 'Comment accéder au premier élément d\'un tableau notes ?',
                'a': 'notes[0]',
                'b': 'notes[1]',
                'c': 'notes(0)',
                'd': 'notes.first',
                'correct': 'a',
                'explain': 'Le premier élément est notes[0].',
            },
            {
                'q': 'Quel est l\'indice du dernier élément d\'un tableau de taille 5 ?',
                'a': '4',
                'b': '5',
                'c': '0',
                'd': '6',
                'correct': 'a',
                'explain': 'Le dernier élément est à l\'indice 4 (taille 5).',
            },
            {
                'q': 'Quelle boucle utilise-t-on pour parcourir un tableau ?',
                'a': 'for',
                'b': 'if',
                'c': 'switch',
                'd': 'do-while',
                'correct': 'a',
                'explain': 'for est utilisé pour parcourir un tableau.',
            },
            {
                'q': 'Que fait notes[2] = 18; ?',
                'a': 'Modifie le troisième élément du tableau',
                'b': 'Ajoute un élément au tableau',
                'c': 'Supprime un élément du tableau',
                'd': 'Affiche le tableau',
                'correct': 'a',
                'explain': 'notes[2] = 18 modifie le troisième élément.',
            },
        ],
    )
    print("    ✍️  Quiz added (5 questions)")

    # ---------- Lesson 9 ----------
    l9 = Lesson.objects.create(
        module=m2,
        title='الدرس 9: الإجراءات والدوال (Procédures et Fonctions)',
        description=(
            'نشرح الدوال (Functions) في لغة C: التعريف، الاستدعاء، '
            'المعاملات، والقيم المرجعة.'
        ),
        order=6,
        video_url=LESSON_VIDEOS[9],
        content_html=(
            '<h2>الإجراءات والدوال (Functions)</h2>'
            '<p>الدالة هي مجموعة من التعليمات تُنفذ عند استدعائها. '
            'تساعد على تنظيم الكود وإعادة استخدامه.</p>'
            '<h3>التعريف:</h3>'
            '<pre><code>int addition(int a, int b) {\n    return a + b;\n}</code></pre>'
            '<h3>الاستدعاء:</h3>'
            '<pre><code>int result = addition(3, 5);\nprintf("%d\\n", result); // 8</code></pre>'
            '<h3>أنواع الدوال:</h3>'
            '<ul>'
            '<li><strong>void:</strong> لا تُرجع قيمة.</li>'
            '<li><strong>int/float/char:</strong> تُرجع قيمة.</li>'
            '</ul>'
            '<pre><code>void afficher() {\n    printf("Hello!\\n");\n}</code></pre>'
        ),
        duration_minutes=14,
        is_open=True,
    )
    print("  📘 Lesson 9 created")

    _create_quiz(
        lesson=l9,
        quiz_title='Quiz 9: Procédures et fonctions',
        pass_percentage=70,
        questions=[
            {
                'q': 'Qu\'est-ce qu\'une fonction ?',
                'a': 'Un bloc de code réutilisable',
                'b': 'Une variable',
                'c': 'Un opérateur',
                'd': 'Un type de données',
                'correct': 'a',
                'explain': 'Une fonction est un bloc de code réutilisable.',
            },
            {
                'q': 'Que fait le mot-clé return ?',
                'a': 'Retourne une valeur depuis une fonction',
                'b': 'Déclare une variable',
                'c': 'Répète une instruction',
                'd': 'Arrête le programme',
                'correct': 'a',
                'explain': 'return retourne une valeur depuis une fonction.',
            },
            {
                'q': 'Que signifie void dans une fonction ?',
                'a': 'La fonction ne retourne pas de valeur',
                'b': 'La fonction retourne un int',
                'c': 'La fonction retourne un float',
                'd': 'La fonction retourne un char',
                'correct': 'a',
                'explain': 'void signifie que la fonction ne retourne pas de valeur.',
            },
            {
                'q': 'Comment appeler une fonction addition(3, 5) ?',
                'a': 'addition(3, 5);',
                'b': 'appel addition(3, 5);',
                'c': 'call addition(3, 5);',
                'd': 'run addition(3, 5);',
                'correct': 'a',
                'explain': 'On appelle une fonction avec son nom et ses arguments.',
            },
            {
                'q': 'Quel est l\'avantage d\'utiliser des fonctions ?',
                'a': 'Organiser le code et le réutiliser',
                'b': 'Ralentir le programme',
                'c': 'Augmenter la mémoire',
                'd': 'Aucun avantage',
                'correct': 'a',
                'explain': 'Les fonctions organisent le code et permettent de le réutiliser.',
            },
        ],
    )
    print("    ✍️  Quiz added (5 questions)")

    # ---------- Lesson 10 ----------
    l10 = Lesson.objects.create(
        module=m2,
        title='الدرس 10: C المتقدمة (Advanced C)',
        description=(
            'نشرح المفاهيم المتقدمة في لغة C: المؤشرات (Pointers)، '
            'الهياكل (Structs)، والملفات (Files).'
        ),
        order=7,
        video_url=LESSON_VIDEOS[10],
        content_html=(
            '<h2>C المتقدمة</h2>'
            '<h3>المؤشرات (Pointers):</h3>'
            '<p>المؤشر هو متغير يخزن عنوانًا في الذاكرة.</p>'
            '<pre><code>int x = 10;\nint *ptr = &amp;x;\nprintf("%d\\n", *ptr); // 10</code></pre>'
            '<h3>الهياكل (Structs):</h3>'
            '<p>الهيكل هو نوع بيانات يجمع عدة متغيرات.</p>'
            '<pre><code>struct Person {\n    char name[50];\n    int age;\n};\nstruct Person p = {"Ali", 20};\nprintf("%s\\n", p.name);</code></pre>'
            '<h3>الملفات (Files):</h3>'
            '<pre><code>FILE *f = fopen("test.txt", "w");\nfprintf(f, "Hello\\n");\nfclose(f);</code></pre>'
        ),
        duration_minutes=15,
        is_open=True,
    )
    print("  📘 Lesson 10 created")

    _create_quiz(
        lesson=l10,
        quiz_title='Quiz 10: C avancé',
        pass_percentage=70,
        questions=[
            {
                'q': 'Qu\'est-ce qu\'un pointeur ?',
                'a': 'Une variable qui stocke une adresse mémoire',
                'b': 'Une variable qui stocke un int',
                'c': 'Une fonction',
                'd': 'Un tableau',
                'correct': 'a',
                'explain': 'Un pointeur stocke une adresse mémoire.',
            },
            {
                'q': 'Que fait &x ?',
                'a': 'Donne l\'adresse de x',
                'b': 'Donne la valeur de x',
                'c': 'Modifie x',
                'd': 'Supprime x',
                'correct': 'a',
                'explain': '&x donne l\'adresse de x.',
            },
            {
                'q': 'Que fait *ptr ?',
                'a': 'Accède à la valeur pointée par ptr',
                'b': 'Donne l\'adresse de ptr',
                'c': 'Modifie ptr',
                'd': 'Supprime ptr',
                'correct': 'a',
                'explain': '*ptr accède à la valeur pointée.',
            },
            {
                'q': 'Qu\'est-ce qu\'un struct ?',
                'a': 'Un type de données qui regroupe plusieurs variables',
                'b': 'Un pointeur',
                'c': 'Une fonction',
                'd': 'Un tableau',
                'correct': 'a',
                'explain': 'Un struct regroupe plusieurs variables.',
            },
            {
                'q': 'Quelle fonction ouvre un fichier en C ?',
                'a': 'fopen()',
                'b': 'open()',
                'c': 'file()',
                'd': 'read()',
                'correct': 'a',
                'explain': 'fopen() ouvre un fichier en C.',
            },
        ],
    )
    print("    ✍️  Quiz added (5 questions)")

    # =========================================================
    # MODULE 3 — Exercises
    # =========================================================
    m3 = Module.objects.create(
        course=course,
        title='الوحدة 3: تمارين',
        description=(
            'تمارين عملية متدرجة — سلسلتان من التمارين.'
        ),
        order=3,
        is_open=True,
        is_published=True,
    )
    print("✅ Module 3 created")

    # ---------- Lesson 11 ----------
    l11 = Lesson.objects.create(
        module=m3,
        title='الدرس 11: سلسلة تمارين C 1',
        description=(
            'نبدأ التطبيق العملي مع تمارين في أساسيات لغة C.'
        ),
        order=1,
        video_url=LESSON_VIDEOS[11],
        content_html=(
            '<h2>سلسلة تمارين C 1</h2>'
            '<p>الآن نطبق ما تعلمناه:</p>'
            '<ul>'
            '<li>تمارين على المتغيرات والعمليات.</li>'
            '<li>تمارين على الشروط والحلقات.</li>'
            '<li>تمارين على الجداول والدوال.</li>'
            '</ul>'
            '<p><strong>نصيحة:</strong> حل التمارين بنفسك قبل مشاهدة الحل.</p>'
        ),
        duration_minutes=20,
        is_open=True,
    )
    print("  📘 Lesson 11 created")

    _create_quiz(
        lesson=l11,
        quiz_title='Quiz 11: Série d\'exercices C 1',
        pass_percentage=70,
        questions=[
            {
                'q': 'Que faut-il faire avant de voir la solution d\'un exercice ?',
                'a': 'Le résoudre soi-même',
                'b': 'Copier la solution',
                'c': 'Ne pas le faire',
                'd': 'Demander à quelqu\'un d\'autre',
                'correct': 'a',
                'explain': 'Il faut résoudre soi-même avant de voir la solution.',
            },
            {
                'q': 'Sur quoi portent les exercices de cette série ?',
                'a': 'Variables, conditions, boucles, tableaux, fonctions',
                'b': 'La cuisine',
                'c': 'Le design',
                'd': 'La musique',
                'correct': 'a',
                'explain': 'Les exercices portent sur ces sujets.',
            },
            {
                'q': 'Pourquoi faire des exercices ?',
                'a': 'Pour appliquer la théorie et maîtriser',
                'b': 'Pour perdre du temps',
                'c': 'Ce n\'est pas utile',
                'd': 'Pour copier',
                'correct': 'a',
                'explain': 'Les exercices permettent d\'appliquer la théorie.',
            },
            {
                'q': 'Combien de séries d\'exercices y a-t-il dans le cours ?',
                'a': '2',
                'b': '1',
                'c': '5',
                'd': '10',
                'correct': 'a',
                'explain': 'Il y a 2 séries d\'exercices.',
            },
        ],
    )
    print("    ✍️  Quiz added (4 questions)")

    # ---------- Lesson 12 ----------
    l12 = Lesson.objects.create(
        module=m3,
        title='الدرس 12: سلسلة تمارين C 2',
        description=(
            'نواصل مع سلسلة ثانية من التمارين — تمارين متقدمة.'
        ),
        order=2,
        video_url=LESSON_VIDEOS[12],
        content_html=(
            '<h2>سلسلة تمارين C 2</h2>'
            '<p>نواصل التطبيق:</p>'
            '<ul>'
            '<li>تمارين متقدمة على المؤشرات.</li>'
            '<li>تمارين على الهياكل (Structs).</li>'
            '<li>تمارين شاملة.</li>'
            '</ul>'
            '<p><strong>نصيحة:</strong> كرر التمارين حتى تتقن.</p>'
        ),
        duration_minutes=20,
        is_open=True,
    )
    print("  📘 Lesson 12 created")

    _create_quiz(
        lesson=l12,
        quiz_title='Quiz 12: Série d\'exercices C 2',
        pass_percentage=70,
        questions=[
            {
                'q': 'Sur quoi portent les exercices de cette série ?',
                'a': 'Pointeurs, structures, exercices complets',
                'b': 'La cuisine',
                'c': 'Le design',
                'd': 'La musique',
                'correct': 'a',
                'explain': 'Les exercices portent sur les pointeurs, structures, etc.',
            },
            {
                'q': 'Que faut-il faire pour maîtriser les exercices ?',
                'a': 'Les répéter',
                'b': 'Les ignorer',
                'c': 'Les copier',
                'd': 'Les oublier',
                'correct': 'a',
                'explain': 'Il faut répéter les exercices pour les maîtriser.',
            },
            {
                'q': 'Quel concept avancé est étudié dans cette série ?',
                'a': 'Les pointeurs',
                'b': 'Les variables',
                'c': 'Les conditions',
                'd': 'Les boucles',
                'correct': 'a',
                'explain': 'Les pointeurs sont un concept avancé étudié dans cette série.',
            },
            {
                'q': 'Pourquoi faire des exercices avancés ?',
                'a': 'Pour approfondir la maîtrise du langage',
                'b': 'Pour perdre du temps',
                'c': 'Ce n\'est pas utile',
                'd': 'Pour copier',
                'correct': 'a',
                'explain': 'Les exercices avancés permettent d\'approfondir la maîtrise.',
            },
        ],
    )
    print("    ✍️  Quiz added (4 questions)")

    # =========================================================
    # MODULE 4 — Project & Conclusion
    # =========================================================
    m4 = Module.objects.create(
        course=course,
        title='الوحدة 4: المشروع والختام',
        description=(
            'المشروع العملي الكامل + حله خطوة بخطوة، ثم الخاتمة والنصائح.'
        ),
        order=4,
        is_open=True,
        is_published=True,
    )
    print("✅ Module 4 created")

    # ---------- Lesson 13 ----------
    l13 = Lesson.objects.create(
        module=m4,
        title='الدرس 13: المشروع العملي (The Project)',
        description=(
            'نقدم المشروع العملي الكامل: ما هو، وما المطلوب إنجازه.'
        ),
        order=1,
        video_url=LESSON_VIDEOS[13],
        content_html=(
            '<h2>المشروع العملي</h2>'
            '<p>المشروع هو تطبيق عملي شامل لكل ما تعلمناه في الدورة.</p>'
            '<h3>ماذا ستفعل؟</h3>'
            '<ul>'
            '<li>بناء برنامج كامل بلغة C.</li>'
            '<li>استخدام المتغيرات، الشروط، الحلقات، الجداول، الدوال.</li>'
            '<li>استخدام المفاهيم المتقدمة (مؤشرات، هياكل، ملفات).</li>'
            '</ul>'
            '<p><strong>الهدف:</strong> أن تثبت أنك قادر على بناء برنامج كامل بنفسك.</p>'
            '<p><strong>نصيحة:</strong> حاول حل المشروع بنفسك قبل مشاهدة الحل.</p>'
        ),
        duration_minutes=15,
        is_open=True,
    )
    print("  📘 Lesson 13 created")

    _create_quiz(
        lesson=l13,
        quiz_title='Quiz 13: Le projet',
        pass_percentage=70,
        questions=[
            {
                'q': 'Qu\'est-ce que le projet de ce cours ?',
                'a': 'Un programme complet en C',
                'b': 'Un dessin',
                'c': 'Un site web',
                'd': 'Une chanson',
                'correct': 'a',
                'explain': 'Le projet est un programme complet en C.',
            },
            {
                'q': 'Que faut-il faire avant de voir la solution du projet ?',
                'a': 'Essayer de le résoudre soi-même',
                'b': 'Copier la solution',
                'c': 'Ne pas le faire',
                'd': 'Demander à quelqu\'un d\'autre',
                'correct': 'a',
                'explain': 'Il faut essayer de résoudre le projet soi-même.',
            },
            {
                'q': 'Quel est l\'objectif du projet ?',
                'a': 'Prouver qu\'on peut construire un programme complet',
                'b': 'Perdre du temps',
                'c': 'Copier du code',
                'd': 'Ne rien faire',
                'correct': 'a',
                'explain': 'L\'objectif est de prouver qu\'on peut construire un programme complet.',
            },
            {
                'q': 'Quels concepts sont utilisés dans le projet ?',
                'a': 'Variables, conditions, boucles, tableaux, fonctions, pointeurs, structures',
                'b': 'Uniquement les variables',
                'c': 'Uniquement les boucles',
                'd': 'Aucun concept',
                'correct': 'a',
                'explain': 'Le projet utilise tous les concepts appris.',
            },
        ],
    )
    print("    ✍️  Quiz added (4 questions)")

    # ---------- Lesson 14 ----------
    l14 = Lesson.objects.create(
        module=m4,
        title='الدرس 14: حل المشروع معًا + النصائح والأخطاء + الخاتمة',
        description=(
            'نحل المشروع خطوة بخطوة معًا، ثم نعرض أهم النصائح '
            'والأخطاء التي يجب تجنبها، ونختم الدورة.'
        ),
        order=2,
        video_url=LESSON_VIDEOS[14],
        content_html=(
            '<h2>حل المشروع معًا</h2>'
            '<p>نحل المشروع خطوة بخطوة، ونشرح كل جزء.</p>'
            '<h3>نصائح مهمة:</h3>'
            '<ul>'
            '<li>اكتب الكود بنفسك — لا تنسخ فقط.</li>'
            '<li>اختبر الكود بعد كل تعديل.</li>'
            '<li>اقرأ رسائل الخطأ (Errors) جيدًا.</li>'
            '<li>استخدم التعليقات (Comments) لفهم الكود.</li>'
            '</ul>'
            '<h3>أخطاء يجب تجنبها:</h3>'
            '<ul>'
            '<li>نسيان الفاصلة المنقوطة (;).</li>'
            '<li>نسيان الأقواس ({}).</li>'
            '<li>استخدام = بدل == في الشروط.</li>'
            '<li>عدم تهيئة المتغيرات.</li>'
            '</ul>'
            '<h3>الخاتمة:</h3>'
            '<p>لقد تعلمت أساسيات لغة C. الآن تحتاج إلى المزيد من التمارين والمشاريع. '
            'نحن نعمل عملنا ونتوكل على الله. ابدأ والتزم.</p>'
        ),
        duration_minutes=15,
        is_open=True,
    )
    print("  📘 Lesson 14 created")

    _create_quiz(
        lesson=l14,
        quiz_title='Quiz 14: Résolution du projet, conseils et conclusion',
        pass_percentage=70,
        questions=[
            {
                'q': 'Que faut-il faire après avoir écrit du code ?',
                'a': 'Le tester',
                'b': 'L\'ignorer',
                'c': 'Le supprimer',
                'd': 'Le copier',
                'correct': 'a',
                'explain': 'Il faut tester le code après l\'avoir écrit.',
            },
            {
                'q': 'Quelle est une erreur courante en C ?',
                'a': 'Oublier le point-virgule (;)',
                'b': 'Utiliser des variables',
                'c': 'Écrire des fonctions',
                'd': 'Utiliser des boucles',
                'correct': 'a',
                'explain': 'Oublier le point-virgule est une erreur courante.',
            },
            {
                'q': 'Que faut-il utiliser pour comparer deux valeurs dans une condition ?',
                'a': '==',
                'b': '=',
                'c': '!=',
                'd': '>',
                'correct': 'a',
                'explain': '== est utilisé pour comparer deux valeurs.',
            },
            {
                'q': 'Quelle est la dernière recommandation du cours ?',
                'a': 'Commencer et s\'engager',
                'b': 'Arrêter',
                'c': 'Ne rien faire',
                'd': 'Oublier',
                'correct': 'a',
                'explain': 'La dernière recommandation est : commencer et s\'engager.',
            },
            {
                'q': 'Que faut-il faire pour maîtriser le langage C ?',
                'a': 'Pratiquer plus d\'exercices et de projets',
                'b': 'Ne rien faire',
                'c': 'Oublier le cours',
                'd': 'Arrêter',
                'correct': 'a',
                'explain': 'Il faut pratiquer plus d\'exercices et de projets.',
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
    print(f"  💰 Price: {course.price} MRU (old price: {course.old_price} MRU)")
    print("=" * 60)
    print("🎉 C Programming Language Masterclass seeded successfully!")
    print("")


if __name__ == '__main__':
    build_course()