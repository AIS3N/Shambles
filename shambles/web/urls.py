from django.urls import path

from . import views

urlpatterns = [
    path('', views.index, name='index'),
    path('test', views.test, name='test'),
    path('delete/<int:video_id>', views.delete_video, name='delete_video'),
    path('download/', views.download, name='download'),
]