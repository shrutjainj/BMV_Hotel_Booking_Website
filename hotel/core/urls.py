from django.urls import path
from . import views

urlpatterns = [
    path('signup/', views.signup, name='signup'),
    path('verify-email/', views.verify_email, name='verify_email'),
    path('', views.home, name='home'),
    path('rooms/', views.room_list, name='rooms'),
    path('about/', views.about, name='about'),
    path('room/<int:id>/', views.room_detail, name="room_detail"),
    path("booking/", views.booking, name="booking"),
    path('success/', views.success, name="success"),
]