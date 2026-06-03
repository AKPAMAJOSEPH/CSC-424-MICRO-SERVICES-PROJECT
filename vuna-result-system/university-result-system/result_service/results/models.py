"""
Result Management Models.

Stores course information and student results.
References user IDs from the Auth Service (not foreign keys,
since this is a separate microservice with its own database).
"""
from django.db import models
from django.core.validators import MinValueValidator, MaxValueValidator


class Course(models.Model):
    """Academic course offered in the university."""
    code = models.CharField(max_length=15, unique=True, db_index=True)
    title = models.CharField(max_length=200)
    credit_units = models.PositiveIntegerField(
        validators=[MinValueValidator(1), MaxValueValidator(6)]
    )
    department = models.CharField(max_length=150)
    semester = models.CharField(
        max_length=10,
        choices=[('first', 'First'), ('second', 'Second')],
        default='first',
    )
    academic_year = models.CharField(max_length=9, help_text='e.g. 2025/2026')
    lecturer_id = models.IntegerField(
        help_text='User ID of the assigned lecturer (from Auth Service).'
    )
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ['code']
        unique_together = ['code', 'academic_year', 'semester']

    def __str__(self):
        return f"{self.code} - {self.title}"


class Result(models.Model):
    """Student result for a specific course."""

    class Grade(models.TextChoices):
        A = 'A', 'A (70-100)'
        B = 'B', 'B (60-69)'
        C = 'C', 'C (50-59)'
        D = 'D', 'D (45-49)'
        E = 'E', 'E (40-44)'
        F = 'F', 'F (0-39)'

    course = models.ForeignKey(
        Course, on_delete=models.CASCADE, related_name='results'
    )
    student_id = models.IntegerField(
        db_index=True,
        help_text='User ID of the student (from Auth Service).'
    )
    student_matric = models.CharField(
        max_length=30,
        help_text='Matric number for display purposes.'
    )
    score = models.DecimalField(
        max_digits=5, decimal_places=2,
        validators=[MinValueValidator(0), MaxValueValidator(100)]
    )
    grade = models.CharField(max_length=2, choices=Grade.choices, blank=True)
    uploaded_by = models.IntegerField(
        help_text='User ID of the lecturer who uploaded this result.'
    )
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        ordering = ['-updated_at']
        unique_together = ['course', 'student_id']

    def __str__(self):
        return f"{self.student_matric} - {self.course.code}: {self.grade}"

    def save(self, *args, **kwargs):
        """Auto-calculate grade from score before saving."""
        self.grade = self.calculate_grade(float(self.score))
        super().save(*args, **kwargs)

    @staticmethod
    def calculate_grade(score):
        if score >= 70:
            return 'A'
        elif score >= 60:
            return 'B'
        elif score >= 50:
            return 'C'
        elif score >= 45:
            return 'D'
        elif score >= 40:
            return 'E'
        return 'F'
