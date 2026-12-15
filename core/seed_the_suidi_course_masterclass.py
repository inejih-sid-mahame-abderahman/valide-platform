# core/seed_architecture_ordinateurs_masterclass.py
"""
Seed: Architecture des Ordinateurs Masterclass (Re7la Platform)
- Course: Architecture des Ordinateurs (Hassaniya + French)
- 4 Modules
- 9 Lessons (with real Google Drive video links)
- 9 Quizzes (one per lesson, questions in French, 4-5 questions each)
- Real, logical quiz questions
- Lessons in Hassaniya, Quizzes in French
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

COURSE_SLUG = 'architecture-ordinateurs-masterclass'

COURSE_THUMBNAIL = (
    'https://res.cloudinary.com/dobbzalqp/image/upload/v1797341699/umlfmp4v3s7s6pfrbnbe.jpg'
)

LESSON_THUMBNAIL = (
    'https://res.cloudinary.com/dobbzalqp/image/upload/v1797341699/umlfmp4v3s7s6pfrbnbe.jpg'
)

# Video links — exactly as provided
LESSON_VIDEOS = {
    1: 'https://drive.google.com/file/d/1cjfpPrFJ7IZyrT188TS83LacaM50BxLI/view?usp=drive_link',
    2: 'https://drive.google.com/file/d/1D9sc1e8q7jqQKGzFvIycJcAtRij5-Ua4/view?usp=drive_link',
    3: 'https://drive.google.com/file/d/19cVWSsyOjRGSmM2jmiLfX_K8bl2XfxKx/view?usp=drive_link',
    4: 'https://drive.google.com/file/d/1gZByhIeecCBQHH8cUUPCTwJ2IV_-6r6y/view?usp=drive_link',
    5: 'https://drive.google.com/file/d/1boMmcnivT2FCKv83V2SHMnEHvKuoXdtr/view?usp=drive_link',
    6: 'https://drive.google.com/file/d/1R_tpJdfENxHvveo_Joe-nNGBgi7tMQ41/view?usp=drive_link',
    7: 'https://drive.google.com/file/d/1ir4iyjte1fABIQDQUOpFVL2dsNKPQdix/view?usp=drive_link',
    8: 'https://drive.google.com/file/d/1ELNFjYMQExwEPUoZpsKPLURvFQMFYMbL/view?usp=drive_link',
    9: 'https://drive.google.com/file/d/1R4cH1bY5ZLI71TUmjMd3OR14BXJcKppB/view?usp=drive_link',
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
    print("🌱 Seeding: Architecture des Ordinateurs Masterclass (Re7la)")
    print("=" * 60)

    _clear_existing()

    # ---------- COURSE ----------
    course = Course.objects.create(
        title='الماستر كلاس الشامل في معمارية الحاسوب',
        slug=COURSE_SLUG,
        short_description=(
            'دورة شاملة في معمارية الحاسوب بالحسانية — من الصفر إلى فهم '
            'كيف يعمل الحاسوب، الدوائر المنطقية، والأنظمة العددية.'
        ),
        full_description=(
            "هذه الدورة هي الماستر كلاس الشامل في معمارية الحاسوب (Architecture des Ordinateurs) "
            "مقدمة بالحسانية. ستتعلم فيها:\n\n"
            "• مقدمة في الحاسوب وكيف يعمل.\n"
            "• مكونات الحاسوب: المعالج، الذاكرة، الساعة، اللوحات، بطاقات الرسومات.\n"
            "• الجبر البولياني (Algèbre de Boole) وقوانينه المهمة.\n"
            "• الأنظمة العددية: العشري، الثنائي، السداسي عشري والتحويل بينها.\n"
            "• الدوائر المنطقية التوافقية (Circuits Combinatoires).\n"
            "• الدوائر المنطقية التتابعية (Circuits Séquentiels).\n"
            "• تمارين عملية متدرجة (سلسلتان).\n"
            "• الخاتمة: ربط النقاط وأدوات الدراسة الذكية (Notebooks, AI).\n\n"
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
            'مرحبًا بك في الدورة، ثم مقدمة في الحاسوب وكيف يعمل.'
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
            'نرحب بك في الدورة، نوضح ما ستدرسه فيها، ثم نبدأ بالفصل الأول: '
            'مقدمة في الحاسوب وكيف يعمل.'
        ),
        order=1,
        video_url=LESSON_VIDEOS[1],
        content_html=(
            '<h2>مرحبًا بك في الماستر كلاس</h2>'
            '<p>هذه الدورة هي <strong>الماستر كلاس الشامل في معمارية الحاسوب</strong>. '
            'سنبني معًا أساسًا صحيحًا من الصفر.</p>'
            '<h3>هيكل الدورة:</h3>'
            '<ul>'
            '<li>الوحدة 1: مقدمة في الحاسوب.</li>'
            '<li>الوحدة 2: معمارية الحاسوب (المكونات، الجبر البولياني، الأنظمة العددية، الدوائر).</li>'
            '<li>الوحدة 3: تمارين عملية.</li>'
            '<li>الوحدة 4: الخاتمة وأدوات الدراسة.</li>'
            '</ul>'
            '<h3>الفصل الأول: مقدمة في الحاسوب</h3>'
            '<p>كيف يعمل الحاسوب؟ ما هي مكوناته الأساسية؟ سنبدأ من الصفر.</p>'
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
                'a': 'La programmation web',
                'b': "L'architecture des ordinateurs",
                'c': 'Le design graphique',
                'd': 'La cuisine',
                'correct': 'b',
                'explain': "Le cours porte sur l'architecture des ordinateurs.",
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
                'q': 'Que study-t-on dans le premier chapitre ?',
                'a': "Introduction à l'ordinateur et son fonctionnement",
                'b': 'Les circuits séquentiels',
                'c': 'Les bases numériques',
                'd': 'Le design',
                'correct': 'a',
                'explain': "Le premier chapitre est une introduction à l'ordinateur.",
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

    # =========================================================
    # MODULE 2 — Architecture des Ordinateurs
    # =========================================================
    m2 = Module.objects.create(
        course=course,
        title='الوحدة 2: معمارية الحاسوب',
        description=(
            'مكونات الحاسوب، الجبر البولياني، الأنظمة العددية، '
            'الدوائر التوافقية والتتابعية.'
        ),
        order=2,
        is_open=True,
        is_published=True,
    )
    print("✅ Module 2 created")

    # ---------- Lesson 2 ----------
    l2 = Lesson.objects.create(
        module=m2,
        title='الدرس 2: مكونات الحاسوب — شرح كل جزء',
        description=(
            'نشرح كل جزء من مكونات الحاسوب: الساعة (Horloge)، الذاكرة (RAM)، '
            'المعالج (Processeur)، اللوحات (Cartes)، بطاقات الرسومات (Cartes Graphiques) '
            '— مع أمثلة على كل منها.'
        ),
        order=1,
        video_url=LESSON_VIDEOS[2],
        content_html=(
            '<h2>مكونات الحاسوب</h2>'
            '<p>الحاسوب يتكون من عدة أجزاء، كل جزء له وظيفة محددة.</p>'
            '<h3>المكونات الأساسية:</h3>'
            '<ul>'
            '<li><strong>الساعة (Horloge):</strong> تنظم توقيت العمليات في الحاسوب.</li>'
            '<li><strong>الذاكرة (RAM):</strong> ذاكرة مؤقتة سريعة، تُفقد بياناتها عند إيقاف التشغيل.</li>'
            '<li><strong>المعالج (Processeur):</strong> عقل الحاسوب، ينفذ التعليمات.</li>'
            '<li><strong>اللوحات (Cartes):</strong> مثل اللوحة الأم (Carte Mère) التي تربط كل شيء.</li>'
            '<li><strong>بطاقات الرسومات (Cartes Graphiques):</strong> تعالج الصور والفيديو.</li>'
            '</ul>'
            '<p><strong>مثال:</strong> عندما تلعب لعبة، المعالج ينفذ التعليمات، '
            'الذاكرة تخزن البيانات المؤقتة، بطاقة الرسومات ترسم الصورة، '
            'والساعة تنظم كل شيء.</p>'
        ),
        duration_minutes=14,
        is_open=True,
    )
    print("  📘 Lesson 2 created")

    _create_quiz(
        lesson=l2,
        quiz_title='Quiz 2: Composants de l\'ordinateur',
        pass_percentage=70,
        questions=[
            {
                'q': 'Quel est le rôle de l\'horloge (Horloge) ?',
                'a': 'Organiser le timing des opérations',
                'b': 'Stocker les données',
                'c': 'Afficher les images',
                'd': 'Connecter les composants',
                'correct': 'a',
                'explain': "L'horloge organise le timing des opérations.",
            },
            {
                'q': 'Que signifie RAM ?',
                'a': 'Random Access Memory',
                'b': 'Read Access Memory',
                'c': 'Rapid Access Module',
                'd': 'Real Access Memory',
                'correct': 'a',
                'explain': 'RAM = Random Access Memory.',
            },
            {
                'q': 'Quel composant est considéré comme le "cerveau" de l\'ordinateur ?',
                'a': 'La RAM',
                'b': 'Le processeur',
                'c': 'La carte graphique',
                'd': "L'horloge",
                'correct': 'b',
                'explain': 'Le processeur est le cerveau de l\'ordinateur.',
            },
            {
                'q': 'Quel est le rôle de la carte graphique ?',
                'a': 'Traiter les images et la vidéo',
                'b': 'Stocker les données',
                'c': 'Organiser le timing',
                'd': 'Connecter les composants',
                'correct': 'a',
                'explain': 'La carte graphique traite les images et la vidéo.',
            },
            {
                'q': 'Que se passe-t-il avec la RAM quand on éteint l\'ordinateur ?',
                'a': 'Ses données sont perdues',
                'b': 'Ses données sont conservées',
                'c': 'Elle devient plus rapide',
                'd': 'Elle se recharge',
                'correct': 'a',
                'explain': 'La RAM est une mémoire temporaire, ses données sont perdues.',
            },
        ],
    )
    print("    ✍️  Quiz added (5 questions)")

    # ---------- Lesson 3 ----------
    l3 = Lesson.objects.create(
        module=m2,
        title='الدرس 3: الجبر البولياني — أهم القوانين للحفظ',
        description=(
            'مقدمة في الجبر البولياني (Algèbre de Boole) وأهميته، '
            'ثم عرض أهم القوانين التي يجب حفظها مثل قوانين دي مورغان (De Morgan) '
            '— لأننا سنستخدمها كثيرًا.'
        ),
        order=2,
        video_url=LESSON_VIDEOS[3],
        content_html=(
            '<h2>الجبر البولياني (Algèbre de Boole)</h2>'
            '<p>الجبر البولياني هو أساس كل الدوائر المنطقية. بدون فهمه، '
            'لن تفهم كيف يعمل الحاسوب.</p>'
            '<h3>لماذا هو مهم؟</h3>'
            '<ul>'
            '<li>كل الدوائر المنطقية مبنية عليه.</li>'
            '<li>يسهل تبسيط الدوائر المعقدة.</li>'
            '<li>يُستخدم في البرمجة والتصميم.</li>'
            '</ul>'
            '<h3>أهم القوانين للحفظ:</h3>'
            '<ul>'
            '<li><strong>قوانين دي مورغان (De Morgan):</strong><br>'
            'NOT (A AND B) = (NOT A) OR (NOT B)<br>'
            'NOT (A OR B) = (NOT A) AND (NOT B)</li>'
            '<li><strong>الهوية:</strong> A AND 1 = A ; A OR 0 = A</li>'
            '<li><strong>الامتصاص:</strong> A AND (A OR B) = A</li>'
            '<li><strong>التوزيع:</strong> A AND (B OR C) = (A AND B) OR (A AND C)</li>'
            '</ul>'
            '<p><strong>نصيحة:</strong> احفظ قوانين دي مورغان جيدًا — سنستخدمها كثيرًا.</p>'
        ),
        duration_minutes=15,
        is_open=True,
    )
    print("  📘 Lesson 3 created")

    _create_quiz(
        lesson=l3,
        quiz_title='Quiz 3: Algèbre de Boole',
        pass_percentage=70,
        questions=[
            {
                'q': 'Que dit la loi de De Morgan pour NOT (A AND B) ?',
                'a': '(NOT A) OR (NOT B)',
                'b': '(NOT A) AND (NOT B)',
                'c': 'A AND B',
                'd': 'A OR B',
                'correct': 'a',
                'explain': 'NOT (A AND B) = (NOT A) OR (NOT B).',
            },
            {
                'q': 'Que vaut A AND 1 ?',
                'a': 'A',
                'b': '1',
                'c': '0',
                'd': 'NOT A',
                'correct': 'a',
                'explain': 'A AND 1 = A (élément neutre).',
            },
            {
                'q': 'Que vaut A OR 0 ?',
                'a': 'A',
                'b': '1',
                'c': '0',
                'd': 'NOT A',
                'correct': 'a',
                'explain': 'A OR 0 = A (élément neutre).',
            },
            {
                'q': 'Que dit la loi de De Morgan pour NOT (A OR B) ?',
                'a': '(NOT A) AND (NOT B)',
                'b': '(NOT A) OR (NOT B)',
                'c': 'A AND B',
                'd': 'A OR B',
                'correct': 'a',
                'explain': 'NOT (A OR B) = (NOT A) AND (NOT B).',
            },
            {
                'q': 'Pourquoi l\'algèbre de Boole est-elle importante ?',
                'a': 'Elle est la base de tous les circuits logiques',
                'b': 'Elle sert uniquement à la cuisine',
                'c': 'Elle n\'est pas importante',
                'd': 'Elle sert à dessiner',
                'correct': 'a',
                'explain': "L'algèbre de Boole est la base de tous les circuits logiques.",
            },
        ],
    )
    print("    ✍️  Quiz added (5 questions)")

    # ---------- Lesson 4 ----------
    l4 = Lesson.objects.create(
        module=m2,
        title='الدرس 4: الأنظمة العددية — العشري، الثنائي، السداسي عشري',
        description=(
            'الحاسوب لا يفهم إلا 0 و 1. نقدم الأنظمة العددية: العشري (Décimal)، '
            'الثنائي (Binaire)، السداسي عشري (Hexadécimal) — وكيف نحول من وإلى كل منها.'
        ),
        order=3,
        video_url=LESSON_VIDEOS[4],
        content_html=(
            '<h2>الأنظمة العددية</h2>'
            '<p>الحاسوب "غبي" — لا يفهم إلا 0 و 1. لكننا نستخدم أنظمة أخرى لتسهيل التعامل.</p>'
            '<h3>الأنظمة الأساسية:</h3>'
            '<ul>'
            '<li><strong>العشري (Décimal):</strong> الأساس 10 — الأرقام 0-9.</li>'
            '<li><strong>الثنائي (Binaire):</strong> الأساس 2 — الأرقام 0 و 1.</li>'
            '<li><strong>السداسي عشري (Hexadécimal):</strong> الأساس 16 — الأرقام 0-9 و A-F.</li>'
            '</ul>'
            '<h3>التحويلات:</h3>'
            '<ul>'
            '<li><strong>من عشري إلى ثنائي:</strong> القسمة المتتالية على 2.</li>'
            '<li><strong>من ثنائي إلى عشري:</strong> جمع قوى 2.</li>'
            '<li><strong>من ثنائي إلى سداسي عشري:</strong> تجميع 4 بتات.</li>'
            '</ul>'
            '<p><strong>مثال:</strong> 13 (عشري) = 1101 (ثنائي) = D (سداسي عشري).</p>'
        ),
        duration_minutes=14,
        is_open=True,
    )
    print("  📘 Lesson 4 created")

    _create_quiz(
        lesson=l4,
        quiz_title='Quiz 4: Systèmes de numération',
        pass_percentage=70,
        questions=[
            {
                'q': 'Quels chiffres l\'ordinateur comprend-il ?',
                'a': '0 et 1',
                'b': '0 à 9',
                'c': 'A à F',
                'd': '1 à 10',
                'correct': 'a',
                'explain': "L'ordinateur ne comprend que 0 et 1.",
            },
            {
                'q': 'Quelle est la base du système décimal ?',
                'a': '2',
                'b': '10',
                'c': '16',
                'd': '8',
                'correct': 'b',
                'explain': 'Le système décimal a pour base 10.',
            },
            {
                'q': 'Quelle est la base du système binaire ?',
                'a': '2',
                'b': '10',
                'c': '16',
                'd': '8',
                'correct': 'a',
                'explain': 'Le système binaire a pour base 2.',
            },
            {
                'q': 'Comment convertir un nombre décimal en binaire ?',
                'a': 'Par divisions successives par 2',
                'b': 'Par multiplications par 10',
                'c': 'Par additions',
                'd': 'Par soustractions',
                'correct': 'a',
                'explain': 'On convertit par divisions successives par 2.',
            },
            {
                'q': 'Que vaut 13 en binaire ?',
                'a': '1101',
                'b': '1011',
                'c': '1110',
                'd': '1001',
                'correct': 'a',
                'explain': '13 en binaire = 1101.',
            },
        ],
    )
    print("    ✍️  Quiz added (5 questions)")

    # ---------- Lesson 5 ----------
    l5 = Lesson.objects.create(
        module=m2,
        title='الدرس 5: الدوائر التوافقية (Circuits Combinatoires)',
        description=(
            'كيف نحول النظري إلى دوائر كهربائية حقيقية، ثم نقدم الدوائر '
            'التوافقية مثل النفي (NOT)، AND، OR — وغيرها.'
        ),
        order=4,
        video_url=LESSON_VIDEOS[5],
        content_html=(
            '<h2>الدوائر التوافقية (Circuits Combinatoires)</h2>'
            '<p>الآن نحول النظري إلى دوائر كهربائية حقيقية.</p>'
            '<h3>البوابات المنطقية الأساسية:</h3>'
            '<ul>'
            '<li><strong>NOT (النفي):</strong> يقلب الإشارة — 0 يصبح 1 و 1 يصبح 0.</li>'
            '<li><strong>AND (و):</strong> الخرج 1 فقط إذا كان كل المدخلات 1.</li>'
            '<li><strong>OR (أو):</strong> الخرج 1 إذا كان أي مدخل 1.</li>'
            '<li><strong>NAND:</strong> عكس AND.</li>'
            '<li><strong>NOR:</strong> عكس OR.</li>'
            '<li><strong>XOR:</strong> الخرج 1 إذا كان المدخلان مختلفين.</li>'
            '</ul>'
            '<h3>خاصية الدوائر التوافقية:</h3>'
            '<p>الخرج يعتمد فقط على المدخلات الحالية — لا ذاكرة.</p>'
        ),
        duration_minutes=13,
        is_open=True,
    )
    print("  📘 Lesson 5 created")

    _create_quiz(
        lesson=l5,
        quiz_title='Quiz 5: Circuits combinatoires',
        pass_percentage=70,
        questions=[
            {
                'q': 'Que fait la porte NOT ?',
                'a': 'Inverse le signal',
                'b': 'Additionne les signaux',
                'c': 'Multiplie les signaux',
                'd': 'Stocke les signaux',
                'correct': 'a',
                'explain': 'La porte NOT inverse le signal.',
            },
            {
                'q': 'Quand la sortie de la porte AND est-elle à 1 ?',
                'a': 'Quand toutes les entrées sont à 1',
                'b': 'Quand une seule entrée est à 1',
                'c': 'Quand toutes les entrées sont à 0',
                'd': 'Toujours',
                'correct': 'a',
                'explain': 'La sortie AND est 1 seulement si toutes les entrées sont 1.',
            },
            {
                'q': 'Quand la sortie de la porte OR est-elle à 1 ?',
                'a': 'Quand au moins une entrée est à 1',
                'b': 'Quand toutes les entrées sont à 0',
                'c': 'Quand toutes les entrées sont à 1',
                'd': 'Jamais',
                'correct': 'a',
                'explain': 'La sortie OR est 1 si au moins une entrée est 1.',
            },
            {
                'q': 'Que fait la porte XOR ?',
                'a': 'Sortie 1 si les entrées sont différentes',
                'b': 'Sortie 1 si les entrées sont identiques',
                'c': 'Inverse le signal',
                'd': 'Stocke les données',
                'correct': 'a',
                'explain': 'XOR donne 1 si les entrées sont différentes.',
            },
            {
                'q': 'De quoi dépend la sortie d\'un circuit combinatoire ?',
                'a': 'Uniquement des entrées actuelles',
                'b': 'De la mémoire',
                'c': 'Du temps',
                'd': 'De l\'horloge',
                'correct': 'a',
                'explain': 'La sortie dépend uniquement des entrées actuelles.',
            },
        ],
    )
    print("    ✍️  Quiz added (5 questions)")

    # ---------- Lesson 6 ----------
    l6 = Lesson.objects.create(
        module=m2,
        title='الدرس 6: الدوائر التتابعية (Circuits Séquentiels)',
        description=(
            'مقدمة كاملة عن الفرق بين الدوائر التوافقية والتتابعية، '
            'ثم تفاصيل الدوائر التتابعية (Flip-Flops، المسجلات، الذاكرة).'
        ),
        order=5,
        video_url=LESSON_VIDEOS[6],
        content_html=(
            '<h2>الدوائر التتابعية (Circuits Séquentiels)</h2>'
            '<h3>الفرق بين التوافقية والتتابعية:</h3>'
            '<ul>'
            '<li><strong>التوافقية:</strong> الخرج يعتمد فقط على المدخلات الحالية — لا ذاكرة.</li>'
            '<li><strong>التتابعية:</strong> الخرج يعتمد على المدخلات الحالية + الحالة السابقة — بها ذاكرة.</li>'
            '</ul>'
            '<h3>مكونات الدوائر التتابعية:</h3>'
            '<ul>'
            '<li><strong>Flip-Flop:</strong> وحدة تخزين 1 بت.</li>'
            '<li><strong>المسجلات (Registres):</strong> مجموعة Flip-Flops.</li>'
            '<li><strong>العدادات (Compteurs):</strong> تعد الأحداث.</li>'
            '<li><strong>الذاكرة (Mémoire):</strong> تخزن البيانات.</li>'
            '</ul>'
            '<p><strong>مثال:</strong> زر التشغيل — يبقى الحاسوب في حالة "تشغيل" حتى بعد رفع إصبعك، '
            'لأن الدائرة التتابعية تتذكر الحالة.</p>'
        ),
        duration_minutes=15,
        is_open=True,
    )
    print("  📘 Lesson 6 created")

    _create_quiz(
        lesson=l6,
        quiz_title='Quiz 6: Circuits séquentiels',
        pass_percentage=70,
        questions=[
            {
                'q': 'Quelle est la différence entre circuit combinatoire et séquentiel ?',
                'a': 'Le séquentiel a une mémoire, le combinatoire non',
                'b': 'Le combinatoire a une mémoire',
                'c': 'Ils sont identiques',
                'd': 'Aucune différence',
                'correct': 'a',
                'explain': 'Le circuit séquentiel a une mémoire, le combinatoire non.',
            },
            {
                'q': 'Que stocke un Flip-Flop ?',
                'a': '1 bit',
                'b': '1 octet',
                'c': '1 Ko',
                'd': '1 Mo',
                'correct': 'a',
                'explain': 'Un Flip-Flop stocke 1 bit.',
            },
            {
                'q': 'Qu\'est-ce qu\'un registre ?',
                'a': 'Un ensemble de Flip-Flops',
                'b': 'Une porte logique',
                'c': 'Un processeur',
                'd': 'Une horloge',
                'correct': 'a',
                'explain': 'Un registre est un ensemble de Flip-Flops.',
            },
            {
                'q': 'De quoi dépend la sortie d\'un circuit séquentiel ?',
                'a': 'Des entrées actuelles et de l\'état précédent',
                'b': 'Uniquement des entrées actuelles',
                'c': 'Du temps uniquement',
                'd': 'De rien',
                'correct': 'a',
                'explain': 'La sortie dépend des entrées et de l\'état précédent.',
            },
            {
                'q': 'Que fait un compteur ?',
                'a': 'Il compte les événements',
                'b': 'Il stocke des images',
                'c': 'Il affiche du texte',
                'd': 'Il connecte les composants',
                'correct': 'a',
                'explain': 'Un compteur compte les événements.',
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

    # ---------- Lesson 7 ----------
    l7 = Lesson.objects.create(
        module=m3,
        title='الدرس 7: سلسلة التمارين 1',
        description=(
            'نبدأ التطبيق العملي مع أكثر من 10 إلى 20 تمرينًا في '
            'الجبر البولياني، الأنظمة العددية، والدوائر التوافقية.'
        ),
        order=1,
        video_url=LESSON_VIDEOS[7],
        content_html=(
            '<h2>سلسلة التمارين 1</h2>'
            '<p>الآن نطبق ما تعلمناه:</p>'
            '<ul>'
            '<li>تمارين على الجبر البولياني (تبسيط الدوائر).</li>'
            '<li>تمارين على التحويل بين الأنظمة العددية.</li>'
            '<li>تمارين على الدوائر التوافقية.</li>'
            '</ul>'
            '<p><strong>نصيحة:</strong> حل التمارين بنفسك قبل مشاهدة الحل.</p>'
        ),
        duration_minutes=20,
        is_open=True,
    )
    print("  📘 Lesson 7 created")

    _create_quiz(
        lesson=l7,
        quiz_title='Quiz 7: Série d\'exercices 1',
        pass_percentage=70,
        questions=[
            {
                'q': 'Que simplifie-t-on avec l\'algèbre de Boole ?',
                'a': 'Les circuits logiques',
                'b': 'Les images',
                'c': 'Les textes',
                'd': 'Les sons',
                'correct': 'a',
                'explain': "L'algèbre de Boole simplifie les circuits logiques.",
            },
            {
                'q': 'Que vaut 1010 en décimal ?',
                'a': '10',
                'b': '8',
                'c': '12',
                'd': '6',
                'correct': 'a',
                'explain': '1010 en binaire = 10 en décimal.',
            },
            {
                'q': 'Que vaut 15 en binaire ?',
                'a': '1111',
                'b': '1010',
                'c': '1100',
                'd': '1001',
                'correct': 'a',
                'explain': '15 en binaire = 1111.',
            },
            {
                'q': 'Quelle est la première étape pour résoudre un exercice ?',
                'a': 'Le résoudre soi-même avant de voir la solution',
                'b': 'Voir la solution directement',
                'c': 'Ne pas le faire',
                'd': 'Copier la solution',
                'correct': 'a',
                'explain': 'Il faut résoudre soi-même avant de voir la solution.',
            },
            {
                'q': 'Sur quoi portent les exercices de cette série ?',
                'a': 'Algèbre de Boole, systèmes numériques, circuits combinatoires',
                'b': 'La cuisine',
                'c': 'Le design',
                'd': 'La musique',
                'correct': 'a',
                'explain': 'Les exercices portent sur ces trois sujets.',
            },
        ],
    )
    print("    ✍️  Quiz added (5 questions)")

    # ---------- Lesson 8 ----------
    l8 = Lesson.objects.create(
        module=m3,
        title='الدرس 8: سلسلة التمارين 2',
        description=(
            'نواصل مع سلسلة ثانية من التمارين — الدوائر التتابعية '
            'وتمارين متقدمة.'
        ),
        order=2,
        video_url=LESSON_VIDEOS[8],
        content_html=(
            '<h2>سلسلة التمارين 2</h2>'
            '<p>نواصل التطبيق:</p>'
            '<ul>'
            '<li>تمارين على الدوائر التتابعية.</li>'
            '<li>تمارين متقدمة على Flip-Flops.</li>'
            '<li>تمارين شاملة.</li>'
            '</ul>'
            '<p><strong>نصيحة:</strong> كرر التمارين حتى تتقن.</p>'
        ),
        duration_minutes=20,
        is_open=True,
    )
    print("  📘 Lesson 8 created")

    _create_quiz(
        lesson=l8,
        quiz_title='Quiz 8: Série d\'exercices 2',
        pass_percentage=70,
        questions=[
            {
                'q': 'Sur quoi portent les exercices de cette série ?',
                'a': 'Les circuits séquentiels',
                'b': 'Les images',
                'c': 'La cuisine',
                'd': 'Le design',
                'correct': 'a',
                'explain': 'Les exercices portent sur les circuits séquentiels.',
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
                'q': 'Quel composant est étudié dans les circuits séquentiels ?',
                'a': 'Le Flip-Flop',
                'b': 'La porte AND',
                'c': 'La porte OR',
                'd': 'La porte NOT',
                'correct': 'a',
                'explain': 'Le Flip-Flop est un composant clé des circuits séquentiels.',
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
            {
                'q': 'Pourquoi faire des exercices ?',
                'a': 'Pour appliquer la théorie et maîtriser',
                'b': 'Pour perdre du temps',
                'c': 'Ce n\'est pas utile',
                'd': 'Pour copier',
                'correct': 'a',
                'explain': 'Les exercices permettent d\'appliquer la théorie.',
            },
        ],
    )
    print("    ✍️  Quiz added (5 questions)")

    # =========================================================
    # MODULE 4 — Conclusion & Tools
    # =========================================================
    m4 = Module.objects.create(
        course=course,
        title='الوحدة 4: الخاتمة وأدوات الدراسة',
        description=(
            'ربط النقاط، أدوات الدراسة الذكية (Notebooks, AI)، والختام.'
        ),
        order=4,
        is_open=True,
        is_published=True,
    )
    print("✅ Module 4 created")

    # ---------- Lesson 9 ----------
    l9 = Lesson.objects.create(
        module=m4,
        title='الدرس 9: الخاتمة — ربط النقاط وأدوات الدراسة الذكية',
        description=(
            'نربط كل ما درسناه حتى الآن، ثم نعرض أدوات تساعدك على الدراسة '
            'بذكاء: الدفاتر (Notebooks) والذكاء الاصطناعي (AI) مثل ChatGPT — '
            'ونختم بأنك تحتاج إلى المزيد من التمارين.'
        ),
        order=1,
        video_url=LESSON_VIDEOS[9],
        content_html=(
            '<h2>الخاتمة — ربط النقاط</h2>'
            '<p>لقد درست:</p>'
            '<ul>'
            '<li>مقدمة في الحاسوب ومكوناته.</li>'
            '<li>الجبر البولياني وقوانينه.</li>'
            '<li>الأنظمة العددية والتحويلات.</li>'
            '<li>الدوائر التوافقية والتتابعية.</li>'
            '<li>تمارين عملية.</li>'
            '</ul>'
            '<h3>أدوات الدراسة الذكية:</h3>'
            '<ul>'
            '<li><strong>الدفاتر (Notebooks):</strong> لتدوين الملاحظات.</li>'
            '<li><strong>الذكاء الاصطناعي (AI):</strong> مثل ChatGPT — اشرح له ما تعلمته واسأله.</li>'
            '</ul>'
            '<p><strong>الرسالة الأخيرة:</strong> تحتاج إلى المزيد من التمارين، '
            'وستكون هذه الدورة أساسًا ممتازًا لمواد أخرى مثل الشبكات (Réseaux) وغيرها. '
            'نحن نعمل عملنا ونتوكل على الله. ابدأ والتزم.</p>'
        ),
        duration_minutes=12,
        is_open=True,
    )
    print("  📘 Lesson 9 created")

    _create_quiz(
        lesson=l9,
        quiz_title='Quiz 9: Conclusion et outils',
        pass_percentage=70,
        questions=[
            {
                'q': 'Quels outils sont recommandés pour étudier plus intelligemment ?',
                'a': 'Les notebooks et l\'IA comme ChatGPT',
                'b': 'La télévision',
                'c': 'Les jeux vidéo',
                'd': 'Rien',
                'correct': 'a',
                'explain': 'Les notebooks et l\'IA comme ChatGPT sont recommandés.',
            },
            {
                'q': 'Que faut-il faire pour maîtriser le cours ?',
                'a': 'Pratiquer plus d\'exercices',
                'b': 'Ne rien faire',
                'c': 'Oublier le cours',
                'd': 'Arrêter',
                'correct': 'a',
                'explain': 'Il faut pratiquer plus d\'exercices.',
            },
            {
                'q': 'Pourquoi ce cours est-il utile pour d\'autres matières ?',
                'a': 'Il sert de base pour les réseaux et autres sujets',
                'b': 'Il n\'est pas utile',
                'c': 'Il sert uniquement à la cuisine',
                'd': 'Il n\'a aucun rapport',
                'correct': 'a',
                'explain': 'Ce cours est une base pour les réseaux et autres sujets.',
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
                'q': 'Comment utiliser l\'IA pour étudier ?',
                'a': 'Lui expliquer ce qu\'on a appris et lui poser des questions',
                'b': 'Ne pas l\'utiliser',
                'c': 'L\'utiliser pour copier',
                'd': 'La jeter',
                'correct': 'a',
                'explain': 'On utilise l\'IA en lui expliquant ce qu\'on a appris et en lui posant des questions.',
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
    print("🎉 Architecture des Ordinateurs Masterclass seeded successfully!")
    print("")


if __name__ == '__main__':
    build_course()