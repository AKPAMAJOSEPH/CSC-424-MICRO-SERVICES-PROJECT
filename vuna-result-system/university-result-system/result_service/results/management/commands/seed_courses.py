"""
Seed courses and sample results for Veritas University (VUNA).

Requires auth_service seed_data to have run first (for user IDs).

Usage:
    python manage.py seed_courses
"""
from django.core.management.base import BaseCommand
from results.models import Course, Result


class Command(BaseCommand):
    help = 'Seeds VUNA courses and sample results'

    def handle(self, *args, **options):
        # ── Courses (lecturer_id=4 = Valentine Nzekah) ──
        courses_data = [
            {'code': 'CSC424', 'title': 'Web Application Technologies', 'credit_units': 3,
             'department': 'Computer Science', 'semester': 'second', 'academic_year': '2025/2026', 'lecturer_id': 4},
            {'code': 'CSC411', 'title': 'Artificial Intelligence', 'credit_units': 3,
             'department': 'Computer Science', 'semester': 'second', 'academic_year': '2025/2026', 'lecturer_id': 4},
            {'code': 'CSC421', 'title': 'Computer Networks & Communication', 'credit_units': 3,
             'department': 'Computer Science', 'semester': 'second', 'academic_year': '2025/2026', 'lecturer_id': 4},
            {'code': 'CSC415', 'title': 'Software Engineering', 'credit_units': 3,
             'department': 'Computer Science', 'semester': 'first', 'academic_year': '2025/2026', 'lecturer_id': 4},
        ]

        for cd in courses_data:
            course, created = Course.objects.get_or_create(
                code=cd['code'], academic_year=cd['academic_year'], semester=cd['semester'],
                defaults=cd
            )
            status = 'Created' if created else 'Exists'
            self.stdout.write(f'  {status}: {course.code} — {course.title}')

        # ── Sample Results ──
        # student_id 1=Azeezat, 2=Abigail, 3=Lisa
        results_data = [
            # Azeezat Lasisi
            {'course_code': 'CSC424', 'student_id': 1, 'student_matric': 'VUG/CSC/22/1001', 'score': 78.5},
            {'course_code': 'CSC411', 'student_id': 1, 'student_matric': 'VUG/CSC/22/1001', 'score': 82.0},
            {'course_code': 'CSC421', 'student_id': 1, 'student_matric': 'VUG/CSC/22/1001', 'score': 65.5},
            {'course_code': 'CSC415', 'student_id': 1, 'student_matric': 'VUG/CSC/22/1001', 'score': 91.0},
            # Abigail Bitrus
            {'course_code': 'CSC424', 'student_id': 2, 'student_matric': 'VUG/CSC/22/1002', 'score': 88.0},
            {'course_code': 'CSC411', 'student_id': 2, 'student_matric': 'VUG/CSC/22/1002', 'score': 72.0},
            {'course_code': 'CSC421', 'student_id': 2, 'student_matric': 'VUG/CSC/22/1002', 'score': 55.5},
            {'course_code': 'CSC415', 'student_id': 2, 'student_matric': 'VUG/CSC/22/1002', 'score': 68.0},
            # Lisa Nina
            {'course_code': 'CSC424', 'student_id': 3, 'student_matric': 'VUG/CSC/22/1003', 'score': 95.0},
            {'course_code': 'CSC411', 'student_id': 3, 'student_matric': 'VUG/CSC/22/1003', 'score': 61.0},
            {'course_code': 'CSC421', 'student_id': 3, 'student_matric': 'VUG/CSC/22/1003', 'score': 74.0},
            {'course_code': 'CSC415', 'student_id': 3, 'student_matric': 'VUG/CSC/22/1003', 'score': 83.5},
        ]

        created_count = 0
        for rd in results_data:
            code = rd.pop('course_code')
            try:
                course = Course.objects.get(code=code, academic_year='2025/2026')
            except Course.DoesNotExist:
                self.stdout.write(self.style.WARNING(f'  Course {code} not found, skipping'))
                continue

            _, created = Result.objects.get_or_create(
                course=course, student_id=rd['student_id'],
                defaults={**rd, 'uploaded_by': 4}
            )
            if created:
                created_count += 1

        self.stdout.write(self.style.SUCCESS(
            f'\\nSeed complete: {created_count} results created.'
        ))
