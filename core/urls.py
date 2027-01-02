# core/urls.py
from django.urls import path
from django.views.generic import TemplateView

from core import views_courses
from . import views

app_name = 'core'

urlpatterns = [
    # =========================================================
    # PUBLIC VIEWS
    # =========================================================
    path('', views.home, name='home'),
    path('products/', views.products, name='products'),
    path('products/<int:pk>/', views.product_details, name='product_detail'),
    path('payment/', views.payment, name='payment'),
    path('course/', views.course, name='course'),
    path('english/', views.english, name='english'),

    # =========================================================
    # STUDENT — Auth
    # =========================================================
    path('signup/', views_courses.student_signup, name='student_signup'),
    path('login/',  views_courses.student_login,  name='student_login'),
    path('logout/', views_courses.student_logout, name='student_logout'),
    path('dashboard/', views_courses.student_dashboard, name='student_dashboard'),

    path('suidicourse/', views.suidischolershipmasterclasscourse, name='suidicourse'),

    # =========================================================
    # STUDENT — Courses
    # =========================================================
    path('courses/', views_courses.student_courses, name='student_courses'),
    path('courses/<slug:slug>/', views_courses.student_course_detail, name='student_course_detail'),
    path('courses/<slug:slug>/payment/', views_courses.student_course_payment, name='student_course_payment'),
    path('courses/<slug:slug>/learn/', views_courses.student_course_learn, name='student_course_learn'),
    path('courses/<slug:slug>/lesson/<int:lesson_id>/', views_courses.student_lesson_detail, name='student_lesson_detail'),
    path('courses/<slug:slug>/lesson/<int:lesson_id>/complete/', views_courses.student_mark_lesson_complete, name='student_mark_lesson_complete'),

    # =========================================================
    # ADMIN PANEL
    # =========================================================
      # NEW: serve the two course landing pages
  path(
        "algorithms.html",
        TemplateView.as_view(template_name="features/algorithms.html"),
        name="algorithms_landing",
    ),
      path(
        "cprogramming.html",
        TemplateView.as_view(template_name="features/cprogramming.html"),
        name="cprogramming",
    ),
         path(
            "analysecourse.html",
            TemplateView.as_view(template_name="features/analysecourse.html"),
            name="analysecourse",
        ),
    
    path(
        "architechuredesordinatures.html",
        TemplateView.as_view(template_name="features/architechuredesordinatures.html"),
        name="architecture_landing",
    ),
    path('panel/login/',       views.admin_login,       name='admin_login'),
    path('panel/logout/',      views.admin_logout,      name='admin_logout'),
# core/urls.py — أضف هذا السطر داخل urlpatterns
path('valide/', views.valide_landing, name='valide_landing'),
    path('panel/',             views.admin_dashboard,   name='admin_dashboard'),
    path('panel/products/',    views.admin_products,    name='admin_products'),
    path('panel/payments/',    views.admin_payments,    name='admin_payments'),
    path('panel/reviews/',     views.admin_reviews,     name='admin_reviews'),
    path('panel/statistics/',  views.admin_statistics,  name='admin_statistics'),
    path('panel/profile/',     views.admin_profile,     name='admin_profile'),
    path('panel/courses/', views.admin_courses, name='admin_courses'),
      path('panel/courses/<int:course_id>/lessons/', views.admin_lessons, name='admin_lessons'),
          path('panel/course-payments/', views.admin_course_payments, name='admin_course_payments'),  
              # =========================================================
    # STUDENT — Quizzes scholerships
    # =========================================================
    path(
        'courses/<slug:slug>/lesson/<int:lesson_id>/quiz/',
        views_courses.student_quiz_take,
        name='student_quiz_take',
    ),
      path(
            'scholerships/',
            views.scholerships,
            name='scholerships',
        ),
    path(
        'courses/<slug:slug>/lesson/<int:lesson_id>/quiz/result/<int:attempt_id>/',
        views_courses.student_quiz_result,
        name='student_quiz_result',
    ),# ← NEW
     # =========================================================
    # ADMIN — Users
    # =========================================================
    path('panel/users/', views.admin_users, name='admin_users'),
    path('panel/users/<int:user_id>/', views.admin_user_detail, name='admin_user_detail'),
        path('accomplishments/', views_courses.student_accomplishments, name='student_accomplishments'), 
            path('profile/', views_courses.student_profile, name='student_profile'), 
                path('coursepayment/', views_courses.student_payment_picker, name='student_payment_picker'), 
]