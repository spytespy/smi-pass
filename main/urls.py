from django.urls import path
from django.contrib.auth import views as auth_views
from . import views

urlpatterns = [
    path('', views.index, name='index'),
    path('leaderboard/', views.leaderboard, name='leaderboard'),
    path('profile/', views.profile, name='profile'),
    path('register/', views.register, name='register'),
    path('login/', auth_views.LoginView.as_view(template_name='login.html'), name='login'),
    path('logout/', auth_views.LogoutView.as_view(next_page='/login/'), name='logout'),
    path('submit-level-request/', views.submit_level_request, name='submit_level_request'),
    path('submit-quest-request/', views.submit_quest_request, name='submit_quest_request'),
    path('my-requests/', views.my_requests, name='my_requests'),
    path('admin-dashboard/', views.admin_dashboard, name='admin_dashboard'),
    path('admin-level-requests/', views.admin_level_requests, name='admin_level_requests'),
    path('admin-quest-requests/', views.admin_quest_requests, name='admin_quest_requests'),
    path('admin-users/', views.admin_users, name='admin_users'),
    path('admin-roles/', views.admin_roles, name='admin_roles'),
]