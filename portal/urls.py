from django.urls import path
from .views import home, LoginAPIView, StudentListCreateAPIView, StudentUpdateDeleteAPIView

urlpatterns = [
    path('', home, name='home'),
    path('login/', LoginAPIView.as_view(), name='login'),
    path('students/', StudentListCreateAPIView.as_view(), name='student-list-create'),
    path('students/<int:pk>/', StudentUpdateDeleteAPIView.as_view(), name='student-update-delete')
]