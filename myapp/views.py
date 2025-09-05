from django.shortcuts import render, redirect, get_object_or_404
from django.urls import reverse_lazy
from django.contrib.auth.views import LoginView, LogoutView
from django.views.generic import TemplateView, DetailView, UpdateView, ListView, CreateView, DeleteView
from django.contrib.auth.mixins import LoginRequiredMixin, UserPassesTestMixin
from django.http import HttpResponseRedirect
from .forms import RegisterForm, ProfileForm, VideoForm, CommentForm
from .models import Video, Comment, Profile, User


from django.db.models import Q
from django.contrib.auth import get_user_model
import random
from django.core.mail import send_mail
from django.conf import settings

User = get_user_model()




def register_view(request):
    if request.method == "POST":
        form = RegisterForm(request.POST)
        if form.is_valid():
            username = form.cleaned_data["username"]
            email = form.cleaned_data["email"]
            password = form.cleaned_data["password1"]

            code = str(random.randint(10000, 99999))

            request.session["reg_username"] = username
            request.session["reg_email"] = email
            request.session["reg_password"] = password
            request.session["verification_code"] = code

            send_mail(
                "Коди тасдиқ",
                f"Коди тасдиқи шумо: {code}",
                settings.DEFAULT_FROM_EMAIL,
                [email],
                fail_silently=False,
            )
            return redirect("verify")
    else:
        form = RegisterForm()
    return render(request, "register.html", {"form": form})


def verify_view(request):
    if request.method == "POST":
        code_entered = request.POST.get("code")
        if code_entered == request.session.get("verification_code"):
            user = User.objects.create_user(
                username=request.session["reg_username"],
                email=request.session["reg_email"],
                password=request.session["reg_password"],
            )
            user.save()

            send_mail(
                "Хуш омадед!",
                f"Салом, {user.username}! Шумо бо муваффақият сабт шудед.",
                settings.DEFAULT_FROM_EMAIL,
                [user.email],
                fail_silently=False,
            )

            request.session.flush()
            return render(request, "verify_success.html")
        else:
            return render(request, "verify.html", {"error": "Код нодуруст аст!"})
    return render(request, "verify.html")



class RegisterView(CreateView):
    form_class = RegisterForm
    template_name = "register.html"
    success_url = reverse_lazy("login")


class Base(TemplateView):
    template_name = 'base.html'


class Login(LoginView):
    template_name = 'login.html'
    next_page = reverse_lazy('profile')


class Logout(LogoutView):
    next_page = reverse_lazy('login')


class ProfileView(LoginRequiredMixin, DetailView):
    model = Profile
    template_name = 'profile.html'

    def get_object(self):
        return self.request.user.profile


class EditProfileView(LoginRequiredMixin, UpdateView):
    model = Profile
    form_class = ProfileForm
    template_name = 'edit_profile.html'
    success_url = reverse_lazy('profile')

    def get_object(self):
        return self.request.user.profile

    def get_form_kwargs(self):
        kwargs = super().get_form_kwargs()
        kwargs['user'] = self.request.user  
        return kwargs



class VideoListView(ListView):
    model = Video
    template_name = 'video_list.html'
    context_object_name = 'videos'
    ordering = ['-created_at']
    paginate_by = 9

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        context['total_videos'] = Video.objects.count()
        return context


class VideoCreateView(LoginRequiredMixin, CreateView):
    model = Video
    form_class = VideoForm
    template_name = 'video_create.html'
    success_url = reverse_lazy('video_list')

    def form_valid(self, form):
        form.instance.user = self.request.user
        return super().form_valid(form)


class UsersListView(LoginRequiredMixin, ListView):
    model = User
    template_name = 'users_list.html'
    context_object_name = 'users'
    login_url = 'login'
    redirect_field_name = 'next'

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        context['total_users'] = User.objects.count()
        return context



def video_detail(request, pk):
    video = get_object_or_404(Video, pk=pk)
    comments = video.comments.all()

    if request.method == "POST":
        if not request.user.is_authenticated:
            return redirect('login')
        form = CommentForm(request.POST)
        if form.is_valid():
            comment = form.save(commit=False)
            comment.user = request.user
            comment.video = video
            comment.save()
            return redirect('video_detail', pk=pk)
    else:
        form = CommentForm()

    return render(request, 'video_detail.html', {
        'video': video,
        'comments': comments,
        'form': form,
    })


def like_video(request, pk):
    if not request.user.is_authenticated:
        return redirect('login')

    video = get_object_or_404(Video, pk=pk)
    if request.user in video.likes.all():
        video.likes.remove(request.user)
    else:
        video.likes.add(request.user)
    return HttpResponseRedirect(request.META.get('HTTP_REFERER'))


def search_view(request):
    if not request.user.is_authenticated:
        return redirect('login')

    query = request.GET.get('q')
    videos = Video.objects.none()
    users = User.objects.none()

    if query:
        videos = Video.objects.filter(Q(title__icontains=query) | Q(description__icontains=query))
        users = User.objects.filter(username__icontains=query)

    context = {
        'videos': videos,
        'users': users,
        'query': query,
        'total_videos': Video.objects.count(),
        'total_users': User.objects.count(),
    }
    return render(request, 'search.html', context)


def user_profile_view(request, username):
    user_obj = get_object_or_404(User, username=username)
    videos = user_obj.video_set.all()
    return render(request, 'profile_view.html', {'user_obj': user_obj, 'videos': videos})

    
def profile_view(request, username):
    user_obj = get_object_or_404(User, username=username)
    videos = user_obj.video_set.all()
    context = {
        'user_obj': user_obj,
        'videos': videos,
        'total_videos': Video.objects.count(),
        'total_users': User.objects.count(),
    }
    return render(request, 'profile_view.html', context)


class VideoDeleteView(LoginRequiredMixin, UserPassesTestMixin, DeleteView):
    model = Video
    template_name = 'video_confirm_delete.html'
    success_url = reverse_lazy('video_list')  

    def test_func(self):
        video = self.get_object()
        return self.request.user == video.user

