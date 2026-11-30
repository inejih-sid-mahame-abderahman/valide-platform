# core/seed_french_algorithms_course.py
"""
Seed: French Pseudocode Algorithms Masterclass Course
- Course
- 5 Modules
- 17 Lessons (with real Google Drive video links)
- 17 Quizzes (one per lesson, questions in French)
- Questions per quiz (4-7 questions, content-relevant)
"""

import os
import sys
import django

# ---------- Setup Django ----------
BASE_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, BASE_DIR)

os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'mourischolar.settings')
django.setup()

from decimal import Decimal
from core.models import (
    Course, Module, Lesson,
    LessonQuiz, QuizQuestion,
)


# =========================================================
# CONSTANTS
# =========================================================

COURSE_SLUG = 'french-algorithms-masterclass'

COURSE_THUMBNAIL = (
    'https://res.cloudinary.com/dobbzalqp/image/upload/v1796053003/rchfvdqiar1ceghynsnh.png'
)

LESSON_THUMBNAIL = (
    'https://res.cloudinary.com/dobbzalqp/image/upload/v1796053114/myd2avbdy0osohyc4tnc.png'
)

# Video links mapped to lesson numbers (1-17)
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
}


# =========================================================
# HELPERS
# =========================================================

def _clear_existing():
    """احذف الكورس القديم إن وُجد — للحصول على seed نظيف."""
    old = Course.objects.filter(slug=COURSE_SLUG).first()
    if old:
        print(f"🗑️  Deleting existing course: {old.title}")
        old.delete()


def _create_quiz(lesson, quiz_title, pass_percentage, questions):
    """
    ينشئ Quiz + أسئلة لكل درس.
    questions: list of dicts { q, a, b, c, d, correct, explain }
    """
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


def _make_lesson(module, order, title, description, content_html, duration, is_preview=False):
    """Helper to create a lesson with the shared thumbnail and proper video."""
    lesson = Lesson.objects.create(
        module=module,
        title=title,
        description=description,
        order=order,
        video_url=LESSON_VIDEOS[order if module.order == 1 else _global_lesson_index(module, order)],
        content_html=content_html,
        duration_minutes=duration,
        is_open=True,
        is_preview=is_preview,
        thumbnail_url=LESSON_THUMBNAIL,
    )
    return lesson


# Since each module restarts order, we track global index manually below.

# =========================================================
# COURSE CONTENT
# =========================================================

def build_course():
    print("=" * 60)
    print("🌱 Seeding: French Pseudocode Algorithms Masterclass")
    print("=" * 60)

    _clear_existing()

    # ---------- COURSE ----------
    course = Course.objects.create(
        title='الماستر كلاس الشامل في الخوارزميات (بالفرنسية)',
        slug=COURSE_SLUG,
        short_description=(
            'دورة عملية متكاملة تأخذك من الصفر إلى بناء خوارزميات احترافية بلغة '
            'البسودوكود الفرنسية — من تثبيت بيئة العمل إلى إنجاز مشروع كامل.'
        ),
        full_description=(
            "هذه الدورة الشاملة مصممة للطلاب الذين يريدون إتقان الخوارزميات "
            "بالبسودوكود الفرنسي (Algorithme / Pseudocode) من الأساس حتى المستوى "
            "المتقدم. خلال 17 درسًا عمليًا و5 وحدات متكاملة، ستتعلم:\n\n"
            "• كيف تفكر بطريقة خوارزمية وتحل أي مشكلة برمجية بمنهجية.\n"
            "• تثبيت VS Code وإعداد الإضافات لتشغيل البسودوكود الفرنسي.\n"
            "• المتغيرات، العمليات الحسابية والمنطقية، والشروط (Si / Sinon).\n"
            "• الحلقات التكرارية (Pour / TantQue / Répéter...Jusqu'à).\n"
            "• الجداول (Tableaux) والإجراءات والدوال (Procédures et Fonctions).\n"
            "• حل أكثر من 20 تمرينًا متدرجًا من البسيط إلى المتقدم.\n"
            "• بناء مشروع كامل: نظام إدارة الطلاب (Student Management System).\n\n"
            "الدورة مبنية على منهجية عملية واضحة، مع تمارين وحلول خطوة بخطوة، "
            "وتُختتم بخطة عملية لتعلم البرمجة في عصر الذكاء الاصطناعي."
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
    # MODULE 1 — Introduction & Environment
    # =========================================================
    m1 = Module.objects.create(
        course=course,
        title='الوحدة 1: مقدمة وإعداد بيئة العمل',
        description=(
            'نظرة عامة على الدورة، ثم إعداد VS Code مع الإضافات اللازمة '
            'لتشغيل البسودوكود الفرنسي خطوة بخطوة.'
        ),
        order=1,
        is_open=True,
        is_published=True,
    )
    print("✅ Module 1 created")

    # ---------- Lesson 1 ----------
    l1 = Lesson.objects.create(
        module=m1,
        title='الدرس 1: مقدمة عن الدورة والهيكل العام',
        description=(
            'في هذا الدرس الأول نعرّف بالدورة وهيكلها الكامل: ما هي الوحدات الخمس، '
            'وما المشروع النهائي، وكيف تراجع الدورة بشكل منهجي. ستتعرف على هدف '
            'الدورة وطبيعة المحتوى ونصائح لترتيب وقتك.'
        ),
        order=1,
        video_url=LESSON_VIDEOS[1],
        content_html=(
            '<h2>مرحبًا بك في رحلة الخوارزميات</h2>'
            '<p>هذه الدورة ستأخذك من الصفر إلى بناء خوارزميات احترافية '
            'بالبسودوكود الفرنسي. سنسير معك خطوة بخطوة:</p>'
            '<ul>'
            '<li>ما هي الخوارزمية وكيف تفكر بطريقة خوارزمية.</li>'
            '<li>إعداد بيئة العمل (VS Code + الإضافات).</li>'
            '<li>المتغيرات، العمليات، الشروط، الحلقات، الجداول، الدوال.</li>'
            '<li>تمارين متدرجة من البسيط إلى المتقدم.</li>'
            '<li>مشروع نهائي كامل: نظام إدارة الطلاب.</li>'
            '</ul>'
            '<p><strong>المشروع النهائي:</strong> نظام إدارة الطلاب (Student '
            'Management System) حيث يمكن للمسؤول إضافة، تعديل، حذف، وعرض الطلاب.</p>'
            '<p><strong>تنبيه:</strong> خصّص وقتًا كافيًا لكل درس، ولا تنتقل '
            'للتالي إلا بعد تنفيذ التمارين.</p>'
        ),
        duration_minutes=8,
        is_open=True,
        is_preview=True,
        thumbnail_url=LESSON_THUMBNAIL,
    )
    print("  📘 Lesson 1 created")

    _create_quiz(
        lesson=l1,
        quiz_title='Quiz 1: Introduction au cours',
        pass_percentage=70,
        questions=[
            {
                'q': "Quel est l'objectif principal de ce cours ?",
                'a': 'Apprendre le HTML et CSS',
                'b': "Maîtriser les algorithmes en pseudocode français",
                'c': 'Étudier la médecine',
                'd': 'Apprendre le russe',
                'correct': 'b',
                'explain': "Le cours porte sur les algorithmes en pseudocode français.",
            },
            {
                'q': "Combien de leçons contient ce cours ?",
                'a': '10 leçons',
                'b': '17 leçons',
                'c': '5 leçons',
                'd': '20 leçons',
                'correct': 'b',
                'explain': "Le cours contient 17 leçons réparties en 5 modules.",
            },
            {
                'q': "Quel est le projet final du cours ?",
                'a': 'Un site web',
                'b': 'Un jeu vidéo',
                'c': 'Un système de gestion des étudiants',
                'd': 'Une application mobile',
                'correct': 'c',
                'explain': "Le projet final est un système de gestion des étudiants.",
            },
            {
                'q': "Que doit faire l'administrateur dans le projet final ?",
                'a': 'Ajouter, modifier, supprimer et afficher les étudiants',
                'b': 'Vendre des produits',
                'c': 'Créer des images',
                'd': 'Écrire des poèmes',
                'correct': 'a',
                'explain': "L'admin gère les étudiants (CRUD).",
            },
            {
                'q': "Comment doit-on étudier ce cours ?",
                'a': 'Regarder toutes les vidéos en un jour',
                'b': 'Prendre son temps et faire les exercices',
                'c': 'Sauter les exercices',
                'd': 'Ne rien pratiquer',
                'correct': 'b',
                'explain': "La pratique et le temps sont essentiels.",
            },
        ],
    )
    print("    ✍️  Quiz added (5 questions)")

    # ---------- Lesson 2 ----------
    l2 = Lesson.objects.create(
        module=m1,
        title='الدرس 2: تجهيز بيئة العمل — VS Code والإضافات',
        description=(
            'في هذا الدرس نجهّز بيئة العمل: تثبيت VS Code، تثبيت الإضافات '
            'اللازمة لتشغيل البسودوكود الفرنسي، وضبط الإعدادات. سنتعلم أيضًا '
            'كيفية تحرير الملفات وتشغيل أول سكربت.'
        ),
        order=2,
        video_url=LESSON_VIDEOS[2],
        content_html=(
            '<h2>إعداد بيئة العمل</h2>'
            '<ol>'
            '<li>حمّل VS Code من الموقع الرسمي.</li>'
            '<li>ثبّت الإضافة الخاصة بالبسودوكود الفرنسي (Algo / Pseudocode).</li>'
            '<li>اضبط الإعدادات الأساسية (الخط، الحجم، التشغيل).</li>'
            '<li>أنشئ مجلد المشروع وافتحه في VS Code.</li>'
            '<li>اكتب أول ملف .algo وشغّله.</li>'
            '</ol>'
            '<p><strong>ملاحظة:</strong> الإضافات قد تختلف حسب النظام، لكن الخطوات '
            'الأساسية واحدة.</p>'
        ),
        duration_minutes=12,
        is_open=True,
        thumbnail_url=LESSON_THUMBNAIL,
    )
    print("  📘 Lesson 2 created")

    _create_quiz(
        lesson=l2,
        quiz_title='Quiz 2: Environnement de travail',
        pass_percentage=70,
        questions=[
            {
                'q': "Quel éditeur de code utilise-t-on dans ce cours ?",
                'a': 'Sublime Text',
                'b': 'VS Code',
                'c': 'Notepad',
                'd': 'Eclipse',
                'correct': 'b',
                'explain': "On utilise VS Code.",
            },
            {
                'q': "Que doit-on installer dans VS Code pour exécuter le pseudocode français ?",
                'a': 'Une extension dédiée',
                'b': 'Un jeu',
                'c': 'Un antivirus',
                'd': 'Un navigateur',
                'correct': 'a',
                'explain': "Une extension dédiée au pseudocode français.",
            },
            {
                'q': "Quelle est la première étape pour préparer l'environnement ?",
                'a': 'Télécharger VS Code',
                'b': 'Créer un site web',
                'c': 'Acheter un PC',
                'd': 'Installer Photoshop',
                'correct': 'a',
                'explain': "On commence par télécharger VS Code.",
            },
            {
                'q': "Pourquoi faut-il configurer l'éditeur ?",
                'a': "Pour le rendre plus joli uniquement",
                'b': "Pour faciliter l'écriture et l'exécution du code",
                'c': 'Pour jouer',
                'd': 'Pour rien',
                'correct': 'b',
                'explain': "La configuration facilite le travail.",
            },
            {
                'q': "Que doit-on créer avant d'écrire du code ?",
                'a': 'Un dossier de projet',
                'b': 'Un compte bancaire',
                'c': 'Une carte SIM',
                'd': 'Une imprimante',
                'correct': 'a',
                'explain': "On crée un dossier de projet.",
            },
        ],
    )
    print("    ✍️  Quiz added (5 questions)")

    # =========================================================
    # MODULE 2 — Algorithm Fundamentals
    # =========================================================
    m2 = Module.objects.create(
        course=course,
        title='الوحدة 2: أساسيات الخوارزميات',
        description=(
            'مقدمة في الخوارزميات، التفكير الخوارزمي، العمليات الحسابية والمنطقية، '
            'وأول برنامج.'
        ),
        order=2,
        is_open=True,
        is_published=True,
    )
    print("✅ Module 2 created")

    # ---------- Lesson 3 ----------
    l3 = Lesson.objects.create(
        module=m2,
        title='الدرس 3: مقدمة في الخوارزميات والتفكير الخوارزمي',
        description=(
            'ما هي الخوارزمية؟ كيف نفكر بطريقة خوارزمية؟ ما هي معمارية الخوارزمية '
            '(المدخلات، المعالجة، المخرجات)؟ هذا الدرس يؤسس لكل ما سيأتي بعده.'
        ),
        order=1,
        video_url=LESSON_VIDEOS[3],
        content_html=(
            '<h2>ما هي الخوارزمية؟</h2>'
            '<p>الخوارزمية هي مجموعة خطوات محددة ومنتهية لحل مشكلة معينة.</p>'
            '<h3>معمارية الخوارزمية:</h3>'
            '<ul>'
            '<li><strong>المدخلات (Entrées):</strong> البيانات التي تستقبلها.</li>'
            '<li><strong>المعالجة (Traitement):</strong> الخطوات التي تنفذها.</li>'
            '<li><strong>المخرجات (Sorties):</strong> النتيجة النهائية.</li>'
            '</ul>'
            '<h3>خصائص الخوارزمية الجيدة:</h3>'
            '<ul>'
            '<li>واضحة ومحددة.</li>'
            '<li>منتهية (تنتهي بعد عدد خطوات).</li>'
            '<li>فعالة (تحل المشكلة فعلًا).</li>'
            '</ul>'
        ),
        duration_minutes=14,
        is_open=True,
        thumbnail_url=LESSON_THUMBNAIL,
    )
    print("  📘 Lesson 3 created")

    _create_quiz(
        lesson=l3,
        quiz_title='Quiz 3: Introduction aux algorithmes',
        pass_percentage=70,
        questions=[
            {
                'q': "Qu'est-ce qu'un algorithme ?",
                'a': 'Un jeu vidéo',
                'b': 'Une suite d\'étapes finies pour résoudre un problème',
                'c': 'Un langage de programmation',
                'd': 'Un ordinateur',
                'correct': 'b',
                'explain': "Un algorithme est une suite d'étapes finies.",
            },
            {
                'q': "Quelles sont les trois parties de l'architecture d'un algorithme ?",
                'a': 'Entrées, Traitement, Sorties',
                'b': 'Début, Milieu, Fin',
                'c': 'Rouge, Vert, Bleu',
                'd': 'Lundi, Mardi, Mercredi',
                'correct': 'a',
                'explain': "Entrées, Traitement, Sorties.",
            },
            {
                'q': "Une bonne algorithme doit être :",
                'a': 'Infinie',
                'b': 'Floue',
                'c': 'Finie et claire',
                'd': 'Inutile',
                'correct': 'c',
                'explain': "Une bonne algorithme est finie et claire.",
            },
            {
                'q': "Que signifie 'Entrées' dans un algorithme ?",
                'a': 'Les données reçues',
                'b': 'Le résultat final',
                'c': 'Les erreurs',
                'd': 'Les commentaires',
                'correct': 'a',
                'explain': "Les entrées sont les données reçues.",
            },
            {
                'q': "Que signifie 'Sorties' ?",
                'a': 'Les données reçues',
                'b': 'Le résultat final',
                'c': 'Le début',
                'd': 'Le processeur',
                'correct': 'b',
                'explain': "Les sorties sont le résultat final.",
            },
            {
                'q': "Pourquoi faut-il penser algorithmiquement avant de coder ?",
                'a': "Pour perdre du temps",
                'b': "Pour organiser la solution et éviter les erreurs",
                'c': 'Pour rien',
                'd': 'Pour faire joli',
                'correct': 'b',
                'explain': "Penser d'abord aide à organiser la solution.",
            },
        ],
    )
    print("    ✍️  Quiz added (6 questions)")

    # ---------- Lesson 4 ----------
    l4 = Lesson.objects.create(
        module=m2,
        title='الدرس 4: أساسيات الخوارزميات — أول برنامج (Écrire et Lire)',
        description=(
            'في هذا الدرس نكتب أول برنامج بلغة البسودوكود الفرنسي: كيف نطبع نصًا '
            '(Écrire)، كيف نقرأ مدخلات (Lire)، وكيف نجمع بينهما.'
        ),
        order=2,
        video_url=LESSON_VIDEOS[4],
        content_html=(
            '<h2>أول برنامج</h2>'
            '<pre>'
            'Algorithme Premier\n'
            'Début\n'
            '    Écrire("Bonjour le monde")\n'
            'Fin\n'
            '</pre>'
            '<h3>قراءة المدخلات:</h3>'
            '<pre>'
            'Algorithme Saisie\n'
            'Variables\n'
            '    nom : Chaîne\n'
            'Début\n'
            '    Écrire("Entrez votre nom: ")\n'
            '    Lire(nom)\n'
            '    Écrire("Bonjour ", nom)\n'
            'Fin\n'
            '</pre>'
            '<p><strong>ملاحظة:</strong> Écrire للطباعة، Lire للقراءة.</p>'
        ),
        duration_minutes=12,
        is_open=True,
        thumbnail_url=LESSON_THUMBNAIL,
    )
    print("  📘 Lesson 4 created")

    _create_quiz(
        lesson=l4,
        quiz_title='Quiz 4: Premier programme',
        pass_percentage=70,
        questions=[
            {
                'q': "Quelle instruction permet d'afficher un texte ?",
                'a': 'Lire',
                'b': 'Écrire',
                'c': 'Si',
                'd': 'Pour',
                'correct': 'b',
                'explain': "Écrire permet d'afficher un texte.",
            },
            {
                'q': "Quelle instruction permet de lire une entrée ?",
                'a': 'Écrire',
                'b': 'Lire',
                'c': 'Sinon',
                'd': 'TantQue',
                'correct': 'b',
                'explain': "Lire permet de lire une entrée.",
            },
            {
                'q': "Comment déclare-t-on une variable de type chaîne ?",
                'a': 'nom : Entier',
                'b': 'nom : Chaîne',
                'c': 'nom : Réel',
                'd': 'nom : Booléen',
                'correct': 'b',
                'explain': "Chaîne = texte.",
            },
            {
                'q': "Que fait le programme : Écrire(\"Bonjour\") ?",
                'a': 'Il lit une entrée',
                'b': 'Il affiche Bonjour',
                'c': 'Il calcule',
                'd': 'Il supprime un fichier',
                'correct': 'b',
                'explain': "Écrire affiche le texte.",
            },
            {
                'q': "Quel est le rôle de 'Début' et 'Fin' ?",
                'a': 'Décorer le code',
                'b': 'Délimiter le bloc de l\'algorithme',
                'c': 'Rien',
                'd': 'Afficher du texte',
                'correct': 'b',
                'explain': "Début et Fin délimitent l'algorithme.",
            },
        ],
    )
    print("    ✍️  Quiz added (5 questions)")

    # ---------- Lesson 5 ----------
    l5 = Lesson.objects.create(
        module=m2,
        title='الدرس 5: العمليات الحسابية والمنطقية + تمارين',
        description=(
            'نتعلم العمليات الحسابية (+, -, *, /, Mod, Div) والعمليات المنطقية '
            '(ET, OU, NON)، ثم نطبقها في تمارين عملية.'
        ),
        order=3,
        video_url=LESSON_VIDEOS[5],
        content_html=(
            '<h2>العمليات الحسابية</h2>'
            '<ul>'
            '<li>الجمع: +</li>'
            '<li>الطرح: -</li>'
            '<li>الضرب: *</li>'
            '<li>القسمة: /</li>'
            '<li>باقي القسمة: Mod</li>'
            '<li>القسمة الصحيحة: Div</li>'
            '</ul>'
            '<h2>العمليات المنطقية</h2>'
            '<ul>'
            '<li>و: ET</li>'
            '<li>أو: OU</li>'
            '<li>ليس: NON</li>'
            '</ul>'
            '<h3>مثال:</h3>'
            '<pre>'
            'Algorithme Calcul\n'
            'Variables\n'
            '    a, b, somme : Entier\n'
            'Début\n'
            '    a <- 5\n'
            '    b <- 3\n'
            '    somme <- a + b\n'
            '    Écrire("Somme = ", somme)\n'
            'Fin\n'
            '</pre>'
        ),
        duration_minutes=15,
        is_open=True,
        thumbnail_url=LESSON_THUMBNAIL,
    )
    print("  📘 Lesson 5 created")

    _create_quiz(
        lesson=l5,
        quiz_title='Quiz 5: Opérations',
        pass_percentage=70,
        questions=[
            {
                'q': "Quel opérateur donne le reste d'une division ?",
                'a': '/',
                'b': 'Mod',
                'c': '*',
                'd': '+',
                'correct': 'b',
                'explain': "Mod donne le reste de la division.",
            },
            {
                'q': "Quel opérateur donne la division entière ?",
                'a': 'Div',
                'b': 'Mod',
                'c': '+',
                'd': '-',
                'correct': 'a',
                'explain': "Div donne la division entière.",
            },
            {
                'q': "Que signifie ET en logique ?",
                'a': 'Ou',
                'b': 'Et',
                'c': 'Non',
                'd': 'Xor',
                'correct': 'b',
                'explain': "ET signifie 'et' logique.",
            },
            {
                'q': "Quel est le résultat de 7 Mod 2 ?",
                'a': '1',
                'b': '2',
                'c': '3',
                'd': '0',
                'correct': 'a',
                'explain': "7 = 2*3 + 1, donc Mod = 1.",
            },
            {
                'q': "Que signifie OU en logique ?",
                'a': 'Et',
                'b': 'Ou',
                'c': 'Non',
                'd': 'Pas',
                'correct': 'b',
                'explain': "OU = ou logique.",
            },
            {
                'q': "Quel est le résultat de 10 Div 3 ?",
                'a': '3',
                'b': '1',
                'c': '4',
                'd': '0',
                'correct': 'a',
                'explain': "10 / 3 = 3.33, division entière = 3.",
            },
        ],
    )
    print("    ✍️  Quiz added (6 questions)")

    # =========================================================
    # MODULE 3 — Conditions & Loops
    # =========================================================
    m3 = Module.objects.create(
        course=course,
        title='الوحدة 3: الشروط والحلقات التكرارية',
        description=(
            'نتعلم الشروط (Si / Sinon / Selon) والحلقات التكرارية '
            '(Pour / TantQue / Répéter...Jusqu\'à).'
        ),
        order=3,
        is_open=True,
        is_published=True,
    )
    print("✅ Module 3 created")

    # ---------- Lesson 6 ----------
    l6 = Lesson.objects.create(
        module=m3,
        title='الدرس 6: الشروط — Si, Sinon, Sinon Si, Selon',
        description=(
            'نتعلم الشروط في البسودوكود الفرنسي: Si (بسيط)، Si...Sinon، '
            'Si...Sinon Si...Sinon، وSelon (حالة متعددة).'
        ),
        order=1,
        video_url=LESSON_VIDEOS[6],
        content_html=(
            '<h2>الشروط</h2>'
            '<h3>Si simple :</h3>'
            '<pre>'
            'Si age >= 18 Alors\n'
            '    Écrire("Majeur")\n'
            'FinSi\n'
            '</pre>'
            '<h3>Si...Sinon :</h3>'
            '<pre>'
            'Si note >= 10 Alors\n'
            '    Écrire("Admis")\n'
            'Sinon\n'
            '    Écrire("Échoué")\n'
            'FinSi\n'
            '</pre>'
            '<h3>Selon :</h3>'
            '<pre>'
            'Selon jour\n'
            '    Cas 1 : Écrire("Lundi")\n'
            '    Cas 2 : Écrire("Mardi")\n'
            '    Autre : Écrire("Inconnu")\n'
            'FinSelon\n'
            '</pre>'
        ),
        duration_minutes=16,
        is_open=True,
        thumbnail_url=LESSON_THUMBNAIL,
    )
    print("  📘 Lesson 6 created")

    _create_quiz(
        lesson=l6,
        quiz_title='Quiz 6: Conditions',
        pass_percentage=70,
        questions=[
            {
                'q': "Quelle instruction exprime une condition simple ?",
                'a': 'Pour',
                'b': 'Si',
                'c': 'TantQue',
                'd': 'Lire',
                'correct': 'b',
                'explain': "Si exprime une condition.",
            },
            {
                'q': "Quelle est la bonne syntaxe d'une condition en français ?",
                'a': 'Si condition Alors ... FinSi',
                'b': 'If condition Then ... End',
                'c': 'Si condition ... EndSi',
                'd': 'Condition Si ...',
                'correct': 'a',
                'explain': "Si ... Alors ... FinSi.",
            },
            {
                'q': "Que fait 'Sinon' ?",
                'a': 'Exécute le bloc si la condition est fausse',
                'b': 'Exécute le bloc si la condition est vraie',
                'c': 'Rien',
                'd': 'Arrête le programme',
                'correct': 'a',
                'explain': "Sinon s'exécute si la condition est fausse.",
            },
            {
                'q': "Quelle structure gère plusieurs cas ?",
                'a': 'Pour',
                'b': 'Selon',
                'c': 'Lire',
                'd': 'Écrire',
                'correct': 'b',
                'explain': "Selon gère plusieurs cas.",
            },
            {
                'q': "Que signifie 'FinSi' ?",
                'a': 'Fin de la condition Si',
                'b': 'Début du programme',
                'c': 'Fin du programme',
                'd': 'Début de la boucle',
                'correct': 'a',
                'explain': "FinSi ferme le bloc Si.",
            },
            {
                'q': "Peut-on imbriquer des conditions ?",
                'a': 'Non',
                'b': 'Oui',
                'c': 'Seulement avec Pour',
                'd': 'Seulement avec Selon',
                'correct': 'b',
                'explain': "On peut imbriquer des conditions.",
            },
        ],
    )
    print("    ✍️  Quiz added (6 questions)")

    # ---------- Lesson 7 ----------
    l7 = Lesson.objects.create(
        module=m3,
        title='الدرس 7: الحلقات — Pour (حلقة counted)',
        description=(
            'نتعلم حلقة Pour (For) في البسودوكود الفرنسي: كيف نكرر عملية عددًا '
            'محددًا من المرات، مع أمثلة عملية.'
        ),
        order=2,
        video_url=LESSON_VIDEOS[7],
        content_html=(
            '<h2>حلقة Pour</h2>'
            '<pre>'
            'Pour i de 1 à 10 Faire\n'
            '    Écrire(i)\n'
            'FinPour\n'
            '</pre>'
            '<p>تكرر العملية من 1 إلى 10.</p>'
            '<h3>مثال: مجموع الأعداد من 1 إلى n</h3>'
            '<pre>'
            'Algorithme Somme\n'
            'Variables\n'
            '    i, n, s : Entier\n'
            'Début\n'
            '    s <- 0\n'
            '    Pour i de 1 à n Faire\n'
            '        s <- s + i\n'
            '    FinPour\n'
            '    Écrire("Somme = ", s)\n'
            'Fin\n'
            '</pre>'
        ),
        duration_minutes=14,
        is_open=True,
        thumbnail_url=LESSON_THUMBNAIL,
    )
    print("  📘 Lesson 7 created")

    _create_quiz(
        lesson=l7,
        quiz_title='Quiz 7: Boucle Pour',
        pass_percentage=70,
        questions=[
            {
                'q': "Quelle boucle répète un nombre fixe de fois ?",
                'a': 'TantQue',
                'b': 'Pour',
                'c': 'Répéter',
                'd': 'Si',
                'correct': 'b',
                'explain': "Pour répète un nombre fixe de fois.",
            },
            {
                'q': "Quelle est la syntaxe correcte ?",
                'a': 'Pour i de 1 à 10 Faire ... FinPour',
                'b': 'For i = 1 to 10 ...',
                'c': 'Pour 1 à 10 ...',
                'd': 'Pour i ... Fin',
                'correct': 'a',
                'explain': "Pour i de 1 à 10 Faire ... FinPour.",
            },
            {
                'q': "Que fait 'FinPour' ?",
                'a': 'Ferme la boucle Pour',
                'b': 'Ouvre la boucle',
                'c': 'Arrête le programme',
                'd': 'Rien',
                'correct': 'a',
                'explain': "FinPour ferme la boucle.",
            },
            {
                'q': "Combien de fois s'exécute : Pour i de 1 à 5 Faire ?",
                'a': '4 fois',
                'b': '5 fois',
                'c': '6 fois',
                'd': '0 fois',
                'correct': 'b',
                'explain': "De 1 à 5 inclus = 5 fois.",
            },
            {
                'q': "Peut-on utiliser Pour pour sommer des nombres ?",
                'a': 'Non',
                'b': 'Oui',
                'c': 'Seulement avec TantQue',
                'd': 'Seulement avec Selon',
                'correct': 'b',
                'explain': "Oui, Pour permet de sommer.",
            },
        ],
    )
    print("    ✍️  Quiz added (5 questions)")

    # ---------- Lesson 8 ----------
    l8 = Lesson.objects.create(
        module=m3,
        title='الدرس 8: TantQue و Répéter...Jusqu\'à',
        description=(
            'نتعلم الحلقات الشرطية: TantQue (While) و Répéter...Jusqu\'à '
            '(Do...While)، والفرق بينهما، مع أمثلة وتمارين.'
        ),
        order=3,
        video_url=LESSON_VIDEOS[8],
        content_html=(
            '<h2>TantQue</h2>'
            '<pre>'
            'TantQue i < 10 Faire\n'
            '    Écrire(i)\n'
            '    i <- i + 1\n'
            'FinTantQue\n'
            '</pre>'
            '<h2>Répéter...Jusqu\'à</h2>'
            '<pre>'
            'Répéter\n'
            '    Écrire(i)\n'
            '    i <- i + 1\n'
            'Jusqu\'à i >= 10\n'
            '</pre>'
            '<p><strong>الفرق:</strong> TantQue تتحقق قبل التنفيذ، '
            'Répéter تنفذ أولًا ثم تتحقق.</p>'
        ),
        duration_minutes=15,
        is_open=True,
        thumbnail_url=LESSON_THUMBNAIL,
    )
    print("  📘 Lesson 8 created")

    _create_quiz(
        lesson=l8,
        quiz_title='Quiz 8: TantQue et Répéter',
        pass_percentage=70,
        questions=[
            {
                'q': "Quelle boucle teste la condition avant l'exécution ?",
                'a': 'Répéter',
                'b': 'TantQue',
                'c': 'Pour',
                'd': 'Si',
                'correct': 'b',
                'explain': "TantQue teste avant.",
            },
            {
                'q': "Quelle boucle s'exécute au moins une fois ?",
                'a': 'TantQue',
                'b': 'Répéter',
                'c': 'Pour',
                'd': 'Si',
                'correct': 'b',
                'explain': "Répéter s'exécute au moins une fois.",
            },
            {
                'q': "Quelle est la syntaxe correcte de TantQue ?",
                'a': 'TantQue condition Faire ... FinTantQue',
                'b': 'While condition ...',
                'c': 'TantQue ... Fin',
                'd': 'TantQue condition',
                'correct': 'a',
                'explain': "TantQue ... Faire ... FinTantQue.",
            },
            {
                'q': "Quelle est la syntaxe correcte de Répéter ?",
                'a': 'Répéter ... Jusqu\'à condition',
                'b': 'Répéter ... Fin',
                'c': 'Jusqu\'à ... Répéter',
                'd': 'Répéter condition',
                'correct': 'a',
                'explain': "Répéter ... Jusqu'à condition.",
            },
            {
                'q': "Quel est le risque avec TantQue ?",
                'a': 'Boucle infinie si la condition ne change pas',
                'b': 'Aucun risque',
                'c': 'Toujours une erreur',
                'd': 'Le programme s\'arrête',
                'correct': 'a',
                'explain': "Boucle infinie si la condition reste vraie.",
            },
            {
                'q': "Peut-on utiliser TantQue pour lire plusieurs entrées ?",
                'a': 'Non',
                'b': 'Oui',
                'c': 'Seulement avec Pour',
                'd': 'Seulement avec Si',
                'correct': 'b',
                'explain': "Oui, TantQue permet de lire plusieurs entrées.",
            },
        ],
    )
    print("    ✍️  Quiz added (6 questions)")

    # =========================================================
    # MODULE 4 — Tables, Procedures & Functions
    # =========================================================
    m4 = Module.objects.create(
        course=course,
        title='الوحدة 4: الجداول والإجراءات والدوال',
        description=(
            'نتعلم الجداول (Tableaux) وكيفية التعامل معها، ثم الإجراءات '
            '(Procédures) والدوال (Fonctions).'
        ),
        order=4,
        is_open=True,
        is_published=True,
    )
    print("✅ Module 4 created")

    # ---------- Lesson 9 ----------
    l9 = Lesson.objects.create(
        module=m4,
        title='الدرس 9: الجداول (Tableaux)',
        description=(
            'نتعلم الجداول (Arrays) في البسودوكود الفرنسي: كيف نعرّفها، كيف '
            'نملؤها، كيف نقرأ منها، وكيف نمر عليها بحلقة.'
        ),
        order=1,
        video_url=LESSON_VIDEOS[9],
        content_html=(
            '<h2>تعريف جدول</h2>'
            '<pre>'
            'Variables\n'
            '    notes : Tableau[1..10] de Réel\n'
            'Début\n'
            '    notes[1] <- 15\n'
            '    notes[2] <- 18\n'
            '    Écrire(notes[1])\n'
            'Fin\n'
            '</pre>'
            '<h3>المرور على جدول:</h3>'
            '<pre>'
            'Pour i de 1 à 10 Faire\n'
            '    Écrire(notes[i])\n'
            'FinPour\n'
            '</pre>'
        ),
        duration_minutes=14,
        is_open=True,
        thumbnail_url=LESSON_THUMBNAIL,
    )
    print("  📘 Lesson 9 created")

    _create_quiz(
        lesson=l9,
        quiz_title='Quiz 9: Tableaux',
        pass_percentage=70,
        questions=[
            {
                'q': "Qu'est-ce qu'un tableau ?",
                'a': 'Une variable simple',
                'b': 'Une collection d\'éléments du même type',
                'c': 'Une condition',
                'd': 'Une boucle',
                'correct': 'b',
                'explain': "Un tableau est une collection d'éléments.",
            },
            {
                'q': "Comment déclare-t-on un tableau de 10 réels ?",
                'a': 'notes : Tableau[1..10] de Réel',
                'b': 'notes : Réel[10]',
                'c': 'notes = 10',
                'd': 'Tableau notes',
                'correct': 'a',
                'explain': "Tableau[1..10] de Réel.",
            },
            {
                'q': "Comment accéder au premier élément ?",
                'a': 'notes[0]',
                'b': 'notes[1]',
                'c': 'notes[10]',
                'd': 'notes',
                'correct': 'b',
                'explain': "notes[1] (indice 1 en français).",
            },
            {
                'q': "Quelle boucle permet de parcourir un tableau ?",
                'a': 'Pour',
                'b': 'Si',
                'c': 'Lire',
                'd': 'Écrire',
                'correct': 'a',
                'explain': "Pour parcourt un tableau.",
            },
            {
                'q': "Peut-on stocker des chaînes dans un tableau ?",
                'a': 'Non',
                'b': 'Oui, si déclaré de type Chaîne',
                'c': 'Seulement des réels',
                'd': 'Seulement des entiers',
                'correct': 'b',
                'explain': "Oui, si le type est Chaîne.",
            },
        ],
    )
    print("    ✍️  Quiz added (5 questions)")

    # ---------- Lesson 10 ----------
    l10 = Lesson.objects.create(
        module=m4,
        title='الدرس 10: الإجراءات والدوال (Procédures et Fonctions)',
        description=(
            'نتعلم الفرق بين الإجراء (Procédure) والدالة (Fonction)، كيف نعرّف '
            'كلًا منهما، كيف نستدعيهما، مع أمثلة وتمارين.'
        ),
        order=2,
        video_url=LESSON_VIDEOS[10],
        content_html=(
            '<h2>Procédure</h2>'
            '<pre>'
            'Procédure AfficherBonjour()\n'
            'Début\n'
            '    Écrire("Bonjour")\n'
            'Fin\n'
            '</pre>'
            '<h2>Fonction</h2>'
            '<pre>'
            'Fonction Carre(x : Entier) : Entier\n'
            'Début\n'
            '    Retourner x * x\n'
            'Fin\n'
            '</pre>'
            '<p><strong>الفرق:</strong> الدالة ترجع قيمة، الإجراء لا يرجع.</p>'
        ),
        duration_minutes=16,
        is_open=True,
        thumbnail_url=LESSON_THUMBNAIL,
    )
    print("  📘 Lesson 10 created")

    _create_quiz(
        lesson=l10,
        quiz_title='Quiz 10: Procédures et Fonctions',
        pass_percentage=70,
        questions=[
            {
                'q': "Quelle est la différence entre une procédure et une fonction ?",
                'a': 'Aucune',
                'b': 'La fonction retourne une valeur, la procédure non',
                'c': 'La procédure retourne une valeur',
                'd': 'La fonction ne retourne rien',
                'correct': 'b',
                'explain': "La fonction retourne une valeur.",
            },
            {
                'q': "Quel mot-clé retourne une valeur ?",
                'a': 'Écrire',
                'b': 'Retourner',
                'c': 'Lire',
                'd': 'Si',
                'correct': 'b',
                'explain': "Retourner renvoie une valeur.",
            },
            {
                'q': "Comment appelle-t-on une fonction ?",
                'a': 'Par son nom suivi de parenthèses',
                'b': 'Par un point',
                'c': 'Par Écrire',
                'd': 'Par Lire',
                'correct': 'a',
                'explain': "On appelle par nom + parenthèses.",
            },
            {
                'q': "Une procédure peut-elle avoir des paramètres ?",
                'a': 'Non',
                'b': 'Oui',
                'c': 'Seulement une fonction',
                'd': 'Seulement deux',
                'correct': 'b',
                'explain': "Oui, une procédure peut avoir des paramètres.",
            },
            {
                'q': "Que retourne la fonction Carre(5) ?",
                'a': '5',
                'b': '10',
                'c': '25',
                'd': '0',
                'correct': 'c',
                'explain': "5*5 = 25.",
            },
            {
                'q': "Peut-on appeler une fonction dans une condition ?",
                'a': 'Non',
                'b': 'Oui',
                'c': 'Seulement avec Pour',
                'd': 'Seulement avec TantQue',
                'correct': 'b',
                'explain': "Oui, on peut appeler une fonction dans une condition.",
            },
        ],
    )
    print("    ✍️  Quiz added (6 questions)")

    # =========================================================
    # MODULE 5 — Revision, Exercises, Project
    # =========================================================
    m5 = Module.objects.create(
        course=course,
        title='الوحدة 5: المراجعة، التمارين، والمشروع النهائي',
        description=(
            'مراجعة شاملة، ثم سلسلتان من التمارين (أكثر من 20 تمرينًا)، '
            'ثم المشروع النهائي وحلّه، وأخيرًا خطة التعلم في عصر الذكاء الاصطناعي.'
        ),
        order=5,
        is_open=True,
        is_published=True,
    )
    print("✅ Module 5 created")

    # ---------- Lesson 11 ----------
    l11 = Lesson.objects.create(
        module=m5,
        title='الدرس 11: مراجعة عامة + منهجية حل المشكلات',
        description=(
            'مراجعة شاملة لكل ما تعلمناه، ثم منهجية حل المشكلات الخوارزمية: '
            'كيف تقرأ المشكلة، كيف تفكر قبل الكتابة، كيف تقسّمها، وكيف تحلّها.'
        ),
        order=1,
        video_url=LESSON_VIDEOS[11],
        content_html=(
            '<h2>مراجعة شاملة</h2>'
            '<ul>'
            '<li>المتغيرات والأنواع.</li>'
            '<li>العمليات الحسابية والمنطقية.</li>'
            '<li>الشروط (Si / Sinon / Selon).</li>'
            '<li>الحلقات (Pour / TantQue / Répéter).</li>'
            '<li>الجداول (Tableaux).</li>'
            '<li>الإجراءات والدوال.</li>'
            '</ul>'
            '<h2>منهجية حل المشكلات</h2>'
            '<ol>'
            '<li>اقرأ المشكلة جيدًا.</li>'
            '<li>حدد المدخلات والمخرجات.</li>'
            '<li>قسّم المشكلة إلى خطوات صغيرة.</li>'
            '<li>اكتب الخطوات بالبسودوكود.</li>'
            '<li>راجع ثم نفّذ.</li>'
            '</ol>'
        ),
        duration_minutes=18,
        is_open=True,
        thumbnail_url=LESSON_THUMBNAIL,
    )
    print("  📘 Lesson 11 created")

    _create_quiz(
        lesson=l11,
        quiz_title='Quiz 11: Révision générale',
        pass_percentage=70,
        questions=[
            {
                'q': "Quelle est la première étape pour résoudre un problème ?",
                'a': 'Écrire le code',
                'b': 'Lire et comprendre le problème',
                'c': 'Exécuter',
                'd': 'Rien',
                'correct': 'b',
                'explain': "Comprendre le problème avant tout.",
            },
            {
                'q': "Que doit-on identifier avant d'écrire l'algorithme ?",
                'a': 'Les entrées et les sorties',
                'b': 'Le prix du PC',
                'c': 'La couleur du fond',
                'd': 'Le nom du fichier',
                'correct': 'a',
                'explain': "Identifier entrées et sorties.",
            },
            {
                'q': "Pourquoi diviser un problème en étapes ?",
                'a': "Pour le rendre plus complexe",
                'b': "Pour mieux organiser la solution",
                'c': 'Pour rien',
                'd': 'Pour perdre du temps',
                'correct': 'b',
                'explain': "Diviser aide à organiser la solution.",
            },
            {
                'q': "Quelle structure permet de répéter un bloc ?",
                'a': 'Si',
                'b': 'Pour / TantQue / Répéter',
                'c': 'Écrire',
                'd': 'Lire',
                'correct': 'b',
                'explain': "Pour, TantQue, Répéter.",
            },
            {
                'q': "Quelle structure permet de faire un choix ?",
                'a': 'Si',
                'b': 'Pour',
                'c': 'Lire',
                'd': 'Écrire',
                'correct': 'a',
                'explain': "Si permet de faire un choix.",
            },
            {
                'q': "Quelle structure stocke plusieurs valeurs ?",
                'a': 'Tableau',
                'b': 'Entier',
                'c': 'Chaîne',
                'd': 'Booléen',
                'correct': 'a',
                'explain': "Le tableau stocke plusieurs valeurs.",
            },
        ],
    )
    print("    ✍️  Quiz added (6 questions)")

    # ---------- Lesson 12 ----------
    l12 = Lesson.objects.create(
        module=m5,
        title='الدرس 12: سلسلة تمارين 1 (+10 تمارين)',
        description=(
            'نبدأ سلسلة التمارين الأولى: أكثر من 10 تمارين متدرجة من البسيط '
            'إلى المتقدم، مع التركيز على التفكير قبل كتابة أي كود.'
        ),
        order=2,
        video_url=LESSON_VIDEOS[12],
        content_html=(
            '<h2>تمارين متنوعة</h2>'
            '<ul>'
            '<li>حساب مجموع الأعداد.</li>'
            '<li>إيجاد الأكبر من بين عددين.</li>'
            '<li>التحقق من عدد زوجي/فردي.</li>'
            '<li>حساب المضروب (Factorielle).</li>'
            '<li>التحقق من عدد أولي.</li>'
            '<li>عكس جدول.</li>'
            '<li>البحث عن عنصر في جدول.</li>'
            '<li>حساب المتوسط.</li>'
            '<li>ترتيب جدول (بدائي).</li>'
            '<li>العد التنازلي.</li>'
            '</ul>'
            '<p>لكل تمرين: اقرأ، فكّر، اكتب، جرّب، راجع.</p>'
        ),
        duration_minutes=20,
        is_open=True,
        thumbnail_url=LESSON_THUMBNAIL,
    )
    print("  📘 Lesson 12 created")

    _create_quiz(
        lesson=l12,
        quiz_title='Quiz 12: Série 1',
        pass_percentage=70,
        questions=[
            {
                'q': "Quel algorithme calcule la somme de 1 à n ?",
                'a': 'Pour i de 1 à n, s <- s + i',
                'b': 'Écrire(i)',
                'c': 'Lire(i)',
                'd': 'Si i = n',
                'correct': 'a',
                'explain': "Somme cumulative via Pour.",
            },
            {
                'q': "Comment vérifier si un nombre est pair ?",
                'a': 'n Mod 2 = 0',
                'b': 'n / 2 = 0',
                'c': 'n + 2 = 0',
                'd': 'n - 2 = 0',
                'correct': 'a',
                'explain': "Pair si n Mod 2 = 0.",
            },
            {
                'q': "Quel est le résultat de 5! (factorielle) ?",
                'a': '20',
                'b': '120',
                'c': '60',
                'd': '100',
                'correct': 'b',
                'explain': "5! = 120.",
            },
            {
                'q': "Comment trouver le maximum de deux nombres ?",
                'a': 'Si a > b Alors max <- a Sinon max <- b',
                'b': 'max <- a + b',
                'c': 'max <- a * b',
                'd': 'max <- 0',
                'correct': 'a',
                'explain': "Comparaison Si.",
            },
            {
                'q': "Comment parcourir un tableau ?",
                'a': 'Pour i de 1 à taille',
                'b': 'Écrire(i)',
                'c': 'Lire(i)',
                'd': 'Si i',
                'correct': 'a',
                'explain': "Pour parcourt un tableau.",
            },
            {
                'q': "Avant d'écrire du code, il faut :",
                'a': 'Réfléchir à la logique',
                'b': 'Écrire au hasard',
                'c': 'Copier',
                'd': 'Rien',
                'correct': 'a',
                'explain': "Réfléchir d'abord.",
            },
        ],
    )
    print("    ✍️  Quiz added (6 questions)")

    # ---------- Lesson 13 ----------
    l13 = Lesson.objects.create(
        module=m5,
        title='الدرس 13: سلسلة تمارين 2 (+10 تمارين متقدمة)',
        description=(
            'سلسلة التمارين الثانية: أكثر من 10 تمارين متقدمة تغطي الجداول، '
            'الدوال، والحلقات المتداخلة.'
        ),
        order=3,
        video_url=LESSON_VIDEOS[13],
        content_html=(
            '<h2>تمارين متقدمة</h2>'
            '<ul>'
            '<li>البحث الثنائي (Recherche dichotomique).</li>'
            '<li>الترتيب بالفقاعات (Tri à bulles).</li>'
            '<li>حساب Fibonacci.</li>'
            '<li>تحويل من عشري إلى ثنائي.</li>'
            '<li>عدّ الكلمات في جملة.</li>'
            '<li>قلب سلسلة نصية.</li>'
            '<li>إيجاد القاسم المشترك الأكبر (PGCD).</li>'
            '<li>إيجاد المضاعف المشترك الأصغر (PPCM).</li>'
            '<li>التحقق من متناظر (Palindrome).</li>'
            '<li>حساب القوة (Puissance).</li>'
            '</ul>'
        ),
        duration_minutes=22,
        is_open=True,
        thumbnail_url=LESSON_THUMBNAIL,
    )
    print("  📘 Lesson 13 created")

    _create_quiz(
        lesson=l13,
        quiz_title='Quiz 13: Série 2',
        pass_percentage=70,
        questions=[
            {
                'q': "Qu'est-ce que la recherche dichotomique ?",
                'a': 'Une recherche linéaire',
                'b': 'Une recherche divisant le tableau en deux',
                'c': 'Un tri',
                'd': 'Une boucle',
                'correct': 'b',
                'explain': "Recherche par division.",
            },
            {
                'q': "Quel algorithme trie par comparaisons successives ?",
                'a': 'Tri à bulles',
                'b': 'Recherche',
                'c': 'Somme',
                'd': 'Moyenne',
                'correct': 'a',
                'explain': "Tri à bulles.",
            },
            {
                'q': "Que calcule la suite de Fibonacci ?",
                'a': 'Une somme',
                'b': 'Chaque terme = somme des deux précédents',
                'c': 'Une moyenne',
                'd': 'Un tri',
                'correct': 'b',
                'explain': "F(n) = F(n-1) + F(n-2).",
            },
            {
                'q': "Quel algorithme calcule le PGCD ?",
                'a': 'Algorithme d\'Euclide',
                'b': 'Tri à bulles',
                'c': 'Recherche',
                'd': 'Moyenne',
                'correct': 'a',
                'explain': "Euclide pour PGCD.",
            },
            {
                'q': "Qu'est-ce qu'un palindrome ?",
                'a': 'Un mot qui se lit dans les deux sens',
                'b': 'Un nombre pair',
                'c': 'Un tri',
                'd': 'Une boucle',
                'correct': 'a',
                'explain': "Se lit dans les deux sens.",
            },
            {
                'q': "Comment convertir un décimal en binaire ?",
                'a': 'Divisions successives par 2',
                'b': 'Multiplications par 2',
                'c': 'Additions',
                'd': 'Soustractions',
                'correct': 'a',
                'explain': "Divisions par 2 successives.",
            },
        ],
    )
    print("    ✍️  Quiz added (6 questions)")

    # ---------- Lesson 14 ----------
    l14 = Lesson.objects.create(
        module=m5,
        title='الدرس 14: المشروع النهائي — مقدمة (Student Management System)',
        description=(
            'نبدأ المشروع النهائي: نظام إدارة الطلاب. في هذا الدرس نعرض فكرة '
            'المشروع، المتطلبات، والهيكل العام. سنحلّه بالكامل في الدرس التالي.'
        ),
        order=4,
        video_url=LESSON_VIDEOS[14],
        content_html=(
            '<h2>مشروع: نظام إدارة الطلاب</h2>'
            '<h3>المتطلبات:</h3>'
            '<ul>'
            '<li>إضافة طالب.</li>'
            '<li>تعديل بيانات طالب.</li>'
            '<li>حذف طالب.</li>'
            '<li>عرض قائمة الطلاب.</li>'
            '<li>البحث عن طالب.</li>'
            '</ul>'
            '<h3>الهيكل:</h3>'
            '<ul>'
            '<li>قائمة (Menu) رئيسية.</li>'
            '<li>جدول الطلاب.</li>'
            '<li>دوال لكل عملية.</li>'
            '</ul>'
            '<p>سنجمع كل ما تعلمناه في مشروع واحد.</p>'
        ),
        duration_minutes=15,
        is_open=True,
        thumbnail_url=LESSON_THUMBNAIL,
    )
    print("  📘 Lesson 14 created")

    _create_quiz(
        lesson=l14,
        quiz_title='Quiz 14: Projet - Introduction',
        pass_percentage=70,
        questions=[
            {
                'q': "Quel est le projet final ?",
                'a': 'Un site web',
                'b': 'Un système de gestion des étudiants',
                'c': 'Un jeu vidéo',
                'd': 'Une calculatrice',
                'correct': 'b',
                'explain': "Système de gestion des étudiants.",
            },
            {
                'q': "Que peut faire l'administrateur ?",
                'a': 'Ajouter, modifier, supprimer, afficher',
                'b': 'Seulement ajouter',
                'c': 'Seulement supprimer',
                'd': 'Rien',
                'correct': 'a',
                'explain': "CRUD complet.",
            },
            {
                'q': "Quelle structure stocke les étudiants ?",
                'a': 'Un tableau',
                'b': 'Une variable simple',
                'c': 'Une condition',
                'd': 'Une boucle',
                'correct': 'a',
                'explain': "Un tableau.",
            },
            {
                'q': "Comment organiser le projet ?",
                'a': 'Un menu + des fonctions',
                'b': 'Une seule fonction',
                'c': 'Sans organisation',
                'd': 'Un seul Écrire',
                'correct': 'a',
                'explain': "Menu + fonctions.",
            },
            {
                'q': "Combien d'opérations principales ?",
                'a': '5',
                'b': '1',
                'c': '2',
                'd': '10',
                'correct': 'a',
                'explain': "Ajouter, modifier, supprimer, afficher, rechercher.",
            },
        ],
    )
    print("    ✍️  Quiz added (5 questions)")

    # ---------- Lesson 15 ----------
    l15 = Lesson.objects.create(
        module=m5,
        title='الدرس 15: حل المشروع خطوة بخطوة',
        description=(
            'في هذا الدرس نحل المشروع النهائي بالكامل خطوة بخطوة: من القائمة '
            'الرئيسية إلى كل دالة، مع كتابة الكود كاملًا.'
        ),
        order=5,
        video_url=LESSON_VIDEOS[15],
        content_html=(
            '<h2>حل المشروع</h2>'
            '<p>سنبني الكود كاملًا:</p>'
            '<ol>'
            '<li>تعريف الجدول والدوال.</li>'
            '<li>القائمة الرئيسية (Menu).</li>'
            '<li>دالة الإضافة.</li>'
            '<li>دالة التعديل.</li>'
            '<li>دالة الحذف.</li>'
            '<li>دالة العرض.</li>'
            '<li>دالة البحث.</li>'
            '<li>اختبار المشروع.</li>'
            '</ol>'
            '<p>كل خطوة مشروحة بالتفصيل.</p>'
        ),
        duration_minutes=25,
        is_open=True,
        thumbnail_url=LESSON_THUMBNAIL,
    )
    print("  📘 Lesson 15 created")

    _create_quiz(
        lesson=l15,
        quiz_title='Quiz 15: Solution du projet',
        pass_percentage=70,
        questions=[
            {
                'q': "Par quoi commence-t-on dans la solution ?",
                'a': 'La définition des données et fonctions',
                'b': 'L\'affichage',
                'c': 'La suppression',
                'd': 'La recherche',
                'correct': 'a',
                'explain': "On commence par les données/fonctions.",
            },
            {
                'q': "Quelle fonction affiche le menu ?",
                'a': 'Une fonction dédiée au menu',
                'b': 'La fonction de suppression',
                'c': 'La fonction d\'ajout',
                'd': 'Rien',
                'correct': 'a',
                'explain': "Une fonction dédiée au menu.",
            },
            {
                'q': "Comment ajouter un étudiant ?",
                'a': 'Lire les données et les stocker dans le tableau',
                'b': 'Écrire seulement',
                'c': 'Supprimer',
                'd': 'Rien',
                'correct': 'a',
                'explain': "Lire puis stocker.",
            },
            {
                'q': "Comment supprimer un étudiant ?",
                'a': 'Trouver l\'indice et décaler les éléments',
                'b': 'Écrire',
                'c': 'Lire',
                'd': 'Rien',
                'correct': 'a',
                'explain': "Trouver l'indice et décaler.",
            },
            {
                'q': "Pourquoi tester le projet ?",
                'a': 'Pour vérifier le bon fonctionnement',
                'b': 'Pour rien',
                'c': 'Pour faire joli',
                'd': 'Pour ralentir',
                'correct': 'a',
                'explain': "Tester vérifie le fonctionnement.",
            },
            {
                'q': "Que fait la fonction de recherche ?",
                'a': 'Parcourt le tableau et retourne l\'indice',
                'b': 'Supprime',
                'c': 'Ajoute',
                'd': 'Rien',
                'correct': 'a',
                'explain': "Parcourt et retourne l'indice.",
            },
        ],
    )
    print("    ✍️  Quiz added (6 questions)")

    # ---------- Lesson 16 ----------
    l16 = Lesson.objects.create(
        module=m5,
        title='الدرس 16: نصائح وخاتمة',
        description=(
            'نصائح عملية لتحسين مستواك في الخوارزميات، أخطاء شائعة يجب تجنبها، '
            'وخاتمة الدورة.'
        ),
        order=6,
        video_url=LESSON_VIDEOS[16],
        content_html=(
            '<h2>نصائح ذهبية</h2>'
            '<ul>'
            '<li>تدرّب يوميًا ولو 30 دقيقة.</li>'
            '<li>لا تنتقل لدرس جديد قبل حل تمارين السابق.</li>'
            '<li>اكتب الكود بيدك، لا تنسخ.</li>'
            '<li>راجع الأخطاء وحلّلها.</li>'
            '<li>ابنِ مشاريع صغيرة باستمرار.</li>'
            '</ul>'
            '<h2>أخطاء شائعة</h2>'
            '<ul>'
            '<li>الاستعجال بدون فهم.</li>'
            '<li>نسخ الحلول بدون تحليل.</li>'
            '<li>إهمال التمارين.</li>'
            '<li>عدم المراجعة.</li>'
            '</ul>'
        ),
        duration_minutes=12,
        is_open=True,
        thumbnail_url=LESSON_THUMBNAIL,
    )
    print("  📘 Lesson 16 created")

    _create_quiz(
        lesson=l16,
        quiz_title='Quiz 16: Conseils et conclusion',
        pass_percentage=70,
        questions=[
            {
                'q': "Combien de temps faut-il pratiquer par jour ?",
                'a': '30 minutes minimum',
                'b': '0 minutes',
                'c': '5 minutes',
                'd': 'Une fois par mois',
                'correct': 'a',
                'explain': "Au moins 30 minutes par jour.",
            },
            {
                'q': "Faut-il copier les solutions ?",
                'a': 'Non, il faut comprendre',
                'b': 'Oui, toujours',
                'c': 'Parfois',
                'd': 'Toujours',
                'correct': 'a',
                'explain': "Comprendre plutôt que copier.",
            },
            {
                'q': "Que faut-il faire avant de passer au cours suivant ?",
                'a': 'Faire les exercices du cours actuel',
                'b': 'Rien',
                'c': 'Attendre',
                'd': 'Sauter',
                'correct': 'a',
                'explain': "Faire les exercices avant.",
            },
            {
                'q': "Pourquoi construire des petits projets ?",
                'a': 'Pour pratiquer et progresser',
                'b': 'Pour rien',
                'c': 'Pour perdre du temps',
                'd': 'Pour éviter les exercices',
                'correct': 'a',
                'explain': "Les projets font progresser.",
            },
            {
                'q': "Quel est un bon réflexe après une erreur ?",
                'a': 'Analyser l\'erreur et comprendre',
                'b': 'Abandonner',
                'c': 'Ignorer',
                'd': 'Copier',
                'correct': 'a',
                'explain': "Analyser l'erreur.",
            },
        ],
    )
    print("    ✍️  Quiz added (5 questions)")

    # ---------- Lesson 17 ----------
    l17 = Lesson.objects.create(
        module=m5,
        title='الدرس 17: خطة التعلم في عصر الذكاء الاصطناعي',
        description=(
            'الدرس الأخير: كيف تتعلم البرمجة بشكل احترافي في عصر الذكاء الاصطناعي، '
            'وما الخطوات التالية بعد الدورة.'
        ),
        order=7,
        video_url=LESSON_VIDEOS[17],
        content_html=(
            '<h2>خطة التعلم في عصر الذكاء الاصطناعي</h2>'
            '<ol>'
            '<li>أتقن الأساسيات (خوارزميات، هياكل بيانات).</li>'
            '<li>تعلّم لغة برمجة حقيقية (Python, JS...).</li>'
            '<li>استخدم AI كمساعد، لا كبديل.</li>'
            '<li>ابنِ مشاريع حقيقية.</li>'
            '<li>شارك في مجتمعات المطورين.</li>'
            '<li>تعلّم Git ومهارات العمل الجماعي.</li>'
            '<li>طوّر مهارات حل المشكلات (LeetCode).</li>'
            '</ol>'
            '<p><strong>الرسالة الأخيرة:</strong> البرمجة مهارة تُبنى بالوقت، '
            'والذكاء الاصطناعي أداة تضاعف قدرتك إذا أحسنت استخدامها.</p>'
        ),
        duration_minutes=14,
        is_open=True,
        thumbnail_url=LESSON_THUMBNAIL,
    )
    print("  📘 Lesson 17 created")

    _create_quiz(
        lesson=l17,
        quiz_title='Quiz 17: Plan d\'apprentissage',
        pass_percentage=70,
        questions=[
            {
                'q': "Que faut-il maîtriser en premier ?",
                'a': 'Les bases (algorithmes, structures)',
                'b': 'Les frameworks avancés',
                'c': 'Les jeux vidéo',
                'd': 'Le design',
                'correct': 'a',
                'explain': "Les bases avant tout.",
            },
            {
                'q': "Comment utiliser l'IA ?",
                'a': 'Comme un assistant, pas un remplaçant',
                'b': 'Comme un remplaçant total',
                'c': 'Ne pas l\'utiliser',
                'd': 'Comme un jeu',
                'correct': 'a',
                'explain': "L'IA est un assistant.",
            },
            {
                'q': "Que faut-il construire pour progresser ?",
                'a': 'Des projets réels',
                'b': 'Rien',
                'c': 'Des théories',
                'd': 'Des jeux',
                'correct': 'a',
                'explain': "Des projets réels.",
            },
            {
                'q': "Quel outil aide au travail collaboratif ?",
                'a': 'Git',
                'b': 'Word',
                'c': 'Paint',
                'd': 'Excel',
                'correct': 'a',
                'explain': "Git.",
            },
            {
                'q': "Où pratiquer le problème-solving ?",
                'a': 'LeetCode',
                'b': 'Facebook',
                'c': 'YouTube',
                'd': 'Netflix',
                'correct': 'a',
                'explain': "LeetCode.",
            },
            {
                'q': "La programmation est une compétence qui se construit :",
                'a': 'Avec le temps',
                'b': 'En un jour',
                'c': 'Sans pratique',
                'd': 'Par hasard',
                'correct': 'a',
                'explain': "Avec le temps.",
            },
        ],
    )
    print("    ✍️  Quiz added (6 questions)")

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
    print("🎉 French Pseudocode Algorithms course seeded successfully!")
    print("")


if __name__ == '__main__':
    build_course()