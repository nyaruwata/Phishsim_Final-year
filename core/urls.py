from django.urls import path
from . import views

urlpatterns = [
    # Public
    path('', views.home, name='home'),
    path('register/', views.register_view, name='register'),
    path('login/', views.login_view, name='login'),
    path('logout/', views.logout_view, name='logout'),
    path('contact/', views.contact_view, name='contact'),

    # Admin setup / invitation
    path('admin-setup/', views.admin_setup_page, name='admin_setup_page'),
    path('admin-setup/set-password/<str:token>/', views.admin_set_password, name='admin_set_password'),

    # Authenticated
    path('dashboard/', views.dashboard, name='dashboard'),
    path('assessment/pre/', views.pre_assessment, name='pre_assessment'),
    path('assessment/post/', views.post_assessment, name='post_assessment'),
    path('modules/', views.module_list, name='module_list'),
    path('modules/<int:pk>/', views.module_detail, name='module_detail'),
    path('simulations/', views.simulation_list, name='simulation_list'),
    path('simulations/<int:pk>/', views.simulation_scenario, name='simulation_scenario'),
    path('performance/', views.performance_dashboard, name='performance_dashboard'),
    path('certificate/', views.certificate, name='certificate'),

    # Admin only
    path('analytics/', views.admin_analytics, name='admin_analytics'),
    path('inbox/', views.inbox, name='inbox'),

    # API
    path('api/leaderboard/', views.leaderboard_json, name='leaderboard_json'),
]
