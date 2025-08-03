from django.urls import path
from .views import index_view,dashboard_view ,LoginView, StudentListCreateView, StudentUpdateDeleteView

urlpatterns = [
    path('', index_view, name='index'),
    path('dashboard/', dashboard_view, name='dashboard'),
    path('login/', LoginView.as_view(), name='login'),
    path('students/', StudentListCreateView.as_view(), name='student-list-create'),
    path('students/<int:pk>/', StudentUpdateDeleteView.as_view(), name='student-update-delete')
]