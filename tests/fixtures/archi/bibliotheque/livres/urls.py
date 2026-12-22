from django.urls import path
from . import views
urlpatterns = [path('livres/', views.catalogue), path('livres/<int:pk>/', views.catalogue)]
