from django.contrib import admin
from .models import Course, Result


@admin.register(Course)
class CourseAdmin(admin.ModelAdmin):
    list_display = ('code', 'title', 'credit_units', 'department', 'semester', 'academic_year')
    search_fields = ('code', 'title')
    list_filter = ('semester', 'academic_year', 'department')


@admin.register(Result)
class ResultAdmin(admin.ModelAdmin):
    list_display = ('student_matric', 'course', 'score', 'grade', 'updated_at')
    search_fields = ('student_matric',)
    list_filter = ('grade', 'course')
