from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth import get_user_model, authenticate, login, logout
from django.core.mail import send_mail
from django.conf import settings
from django.views import View
from .models import Course, Enrollment, Grade
from .forms import RegisterForm, LoginForm, CourseForm
import random

User = get_user_model()

class RegisterView(View):
    def get(self, request):
        form = RegisterForm()
        return render(request, 'register.html', {'form': form})

    def post(self, request):
        form = RegisterForm(request.POST)
        if form.is_valid():
            user = form.save(commit=False)
            user.is_active = False
            user.save()

            code = random.randint(10000, 99999)
            request.session['verification_code'] = code
            request.session['user_id'] = user.id

            send_mail(
                'Коди тасдиқ',
                f'Коди шумо барои верификатсия: {code}',
                settings.EMAIL_HOST_USER,
                [user.email],
                fail_silently=False,
            )
            return redirect('verify')
        return render(request, 'register.html', {'form': form})

class VerifyEmailView(View):
    def get(self, request):
        return render(request, 'verify.html')

    def post(self, request):
        code = request.POST.get('code')
        if str(code) == str(request.session.get('verification_code')):
            user = User.objects.get(id=request.session['user_id'])
            user.is_active = True
            user.save()
            return redirect('login')
        return render(request, 'verify.html', {'error': 'Код нодуруст аст'})

class LoginView(View):
    def get(self, request):
        form = LoginForm()
        return render(request, 'login.html', {'form': form})

    def post(self, request):
        form = LoginForm(request.POST)
        if form.is_valid():
            username = form.cleaned_data['username']
            password = form.cleaned_data['password']
            user = authenticate(request, username=username, password=password)
            if user:
                login(request, user)
                if user.role == 'admin':
                    return redirect('admin_dashboard')
                elif user.role == 'teacher':
                    return redirect('teacher_dashboard')
                else:
                    return redirect('student_dashboard')
            return render(request, 'login.html', {'form': form, 'error': 'Username ё password нодуруст аст'})
        return render(request, 'login.html', {'form': form})

class LogoutView(View):
    def post(self, request):
        logout(request)
        return redirect('login')

class BaseView(View):
    def get(self, request):
        return render(request, 'base.html')

class AdminDashboardView(View):
    def get(self, request):
        if not request.user.is_authenticated or request.user.role != 'admin':
            return redirect('login')
        courses = Course.objects.all()
        students = User.objects.filter(role='student')
        teachers = User.objects.filter(role='teacher')
        return render(request, 'admin_dashboard.html', {
            'courses': courses,
            'students': students,
            'teachers': teachers,
        })

class CreateCourseView(View):
    def get(self, request):
        if not request.user.is_authenticated or request.user.role != 'admin':
            return redirect('login')
        form = CourseForm()
        return render(request, 'create_course.html', {'form': form})

    def post(self, request):
        if not request.user.is_authenticated or request.user.role != 'admin':
            return redirect('login')
        form = CourseForm(request.POST)
        if form.is_valid():
            course = form.save(commit=False)
            course.save()
            form.save_m2m() 

            for student in form.cleaned_data['students']:
                Enrollment.objects.get_or_create(student=student, course=course)

            return redirect('admin_dashboard')
        return render(request, 'create_course.html', {'form': form})

class TeacherDashboardView(View):
    def get(self, request):
        if not request.user.is_authenticated or request.user.role != 'teacher':
            return redirect('login')
        courses = Course.objects.filter(teachers=request.user)
        course_enrollments = {}
        for course in courses:
            enrollments = Enrollment.objects.filter(course=course)
            course_enrollments[course] = enrollments
        return render(request, 'teacher_dashboard.html', {'course_enrollments': course_enrollments})

class AddGradeView(View):
    def get(self, request, enrollment_id):
        if not request.user.is_authenticated or request.user.role != 'teacher':
            return redirect('login')
        enrollment = get_object_or_404(Enrollment, id=enrollment_id, course__teachers=request.user)
        return render(request, 'add_grade.html', {'enrollment': enrollment})

    def post(self, request, enrollment_id):
        if not request.user.is_authenticated or request.user.role != 'teacher':
            return redirect('login')
        enrollment = get_object_or_404(Enrollment, id=enrollment_id, course__teachers=request.user)
        grade_value = request.POST.get('grade')
        Grade.objects.create(
            enrollment=enrollment,
            teacher=request.user,
            grade=grade_value
        )
        return redirect('teacher_dashboard')

class StudentDashboardView(View):
    def get(self, request):
        if not request.user.is_authenticated or request.user.role != 'student':
            return redirect('login')
        enrollments = Enrollment.objects.filter(student=request.user)
        grades = Grade.objects.filter(enrollment__student=request.user)
        return render(request, 'student_dashboard.html', {
            'enrollments': enrollments,
            'grades': grades,
        })

class TeacherCourseDetailView(View):
    def get(self, request, course_id):
        if not request.user.is_authenticated or request.user.role != 'teacher':
            return redirect('login')
        
        course = get_object_or_404(Course, id=course_id, teachers=request.user)
        enrollments = Enrollment.objects.filter(course=course)
        
        return render(request, 'teacher_course_detail.html', {
            'course': course,
            'enrollments': enrollments
        })
