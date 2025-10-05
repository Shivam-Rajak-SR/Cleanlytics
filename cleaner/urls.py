from django.urls import path
from . import views

app_name = 'cleaner'

urlpatterns = [
    path('', views.index, name='index'),
    path('app/', views.app_page, name='app'),
    path('upload/', views.upload_file, name='upload'),
    path('clean/', views.clean_data, name='clean'),
    path('generate-charts/', views.generate_charts, name='generate_charts'),
    path('download/cleaned/<str:filename>/', views.download_cleaned, name='download_cleaned'),
]