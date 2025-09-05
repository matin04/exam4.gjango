from django.urls import path
from .views import *

urlpatterns = [
    path("", BaseView.as_view(), name="base"),

    path("register/", RegisterView.as_view(), name="register"),
    path("verify/", VerifyEmailView.as_view(), name="verify"),

    path("login/", LoginView.as_view(), name="login"),
    path("logout/", LogoutView.as_view(), name="logout"), 

    path("admin-dashboard/", AdminDashboardView.as_view(), name="admin_dashboard"),
    path("teacher-dashboard/", TeacherDashboardView.as_view(), name="teacher_dashboard"),
    path("student-dashboard/", StudentDashboardView.as_view(), name="student_dashboard"),

    path("add-grade/<int:enrollment_id>/", AddGradeView.as_view(), name="add_grade"),

    path("create-course/", CreateCourseView.as_view(), name="create_course"),
    path("teacher-course/<int:course_id>/", TeacherCourseDetailView.as_view(), name="teacher_course_detail"),

]
