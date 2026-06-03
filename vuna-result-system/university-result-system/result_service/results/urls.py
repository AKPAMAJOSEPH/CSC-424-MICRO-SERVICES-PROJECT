"""Result Management URL routes."""
from django.urls import path
from .views import (
    CourseListCreateView,
    CourseDetailView,
    ResultListCreateView,
    ResultBulkUploadView,
    ResultDetailView,
    StudentResultsView,
    ServiceHealthView,
)

urlpatterns = [
    # Courses
    path('courses/', CourseListCreateView.as_view(), name='course-list-create'),
    path('courses/<int:pk>/', CourseDetailView.as_view(), name='course-detail'),

    # Results
    path('results/', ResultListCreateView.as_view(), name='result-list-create'),
    path('results/bulk/', ResultBulkUploadView.as_view(), name='result-bulk-upload'),
    path('results/<int:pk>/', ResultDetailView.as_view(), name='result-detail'),
    path('results/student/<int:student_id>/', StudentResultsView.as_view(), name='student-results'),

    # Health
    path('health/', ServiceHealthView.as_view(), name='health'),
]
