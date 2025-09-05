from django import forms
from django.contrib.auth.forms import UserCreationForm
from .models import *
import random
from django.contrib.auth import authenticate
from django.shortcuts import render, redirect
from django.views import View

class RegisterForm(UserCreationForm):
    email = forms.EmailField()
    role = forms.ChoiceField(choices=User.ROLE_CHOICES)  

    class Meta:
        model = User
        fields = ['username', 'email', 'role', 'password1', 'password2']  

    def save(self, commit=True):
        user = super().save(commit=False)
        user.role = self.cleaned_data['role'] 
        user.is_active = False 
        if commit:
            user.save()
        return user



class LoginForm(forms.Form):
    username = forms.CharField(max_length=150)
    password = forms.CharField(widget=forms.PasswordInput)

    def clean(self):
        cleaned_data = super().clean()
        username = cleaned_data.get("username")
        password = cleaned_data.get("password")

        if username and password:
            user = authenticate(username=username, password=password)
            if not user:
                raise forms.ValidationError("Username ё password нодуруст аст")
        return cleaned_data

class CourseForm(forms.ModelForm):
    teachers = forms.ModelMultipleChoiceField(
        queryset=User.objects.filter(role='teacher'),
        widget=forms.CheckboxSelectMultiple,
        required=True
    )
    students = forms.ModelMultipleChoiceField(
        queryset=User.objects.filter(role='student'),
        widget=forms.CheckboxSelectMultiple,
        required=False
    )

    class Meta:
        model = Course
        fields = ['title', 'description', 'category', 'teachers', 'students']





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
            return redirect('admin_dashboard')
        return render(request, 'create_course.html', {'form': form})
