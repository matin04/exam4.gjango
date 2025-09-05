from django.urls import path
from .views import *

urlpatterns = [
    path('base/', Base.as_view(), name='base'),
    path('login/', Login.as_view(), name='login'),
    path('logout/', Logout.as_view(), name='logout'),
    
    path('register/', register_view, name='register'),
    path('verify/', verify_view, name='verify'),
    
    path('profile/', ProfileView.as_view(), name='profile'),
    path('profile/edit/', EditProfileView.as_view(), name='edit_profile'),

    path('videos/', VideoListView.as_view(), name='video_list'),
    path('videos/add/', VideoCreateView.as_view(), name='video_add'),
    path('videos/<int:pk>/', video_detail, name='video_detail'),
    path('videos/<int:pk>/like/', like_video, name='like_video'),
    path('search/', search_view, name='search'),
    path('user/<str:username>/', user_profile_view, name='user_profile'),
    path('users/', UsersListView.as_view(), name='users_list'),
    path('videos/<int:pk>/delete/', VideoDeleteView.as_view(), name='video_delete'),

]

