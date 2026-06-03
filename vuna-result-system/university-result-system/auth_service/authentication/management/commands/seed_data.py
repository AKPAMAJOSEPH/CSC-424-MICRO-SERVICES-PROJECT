"""
Seed data for Veritas University (VUNA) Result Management System.

Creates demo users for testing:
    Students:  Azeezat Lasisi, Abigail Bitrus, Lisa Nina
    Admins:    Akpama Joseph, Daniel Solomon
    Lecturer:  Valentine Nzekah

Usage:
    python manage.py seed_data
"""
from django.core.management.base import BaseCommand
from authentication.models import User


class Command(BaseCommand):
    help = 'Seeds the database with VUNA demo users'

    def handle(self, *args, **options):
        users = [
            # ── Students ────────────────────────────────────
            {
                'email': 'azeezat.lasisi@veritas.edu.ng',
                'first_name': 'Azeezat',
                'last_name': 'Lasisi',
                'password': 'VunaStudent1',
                'role': 'student',
                'matric_number': 'VUG/CSC/22/1001',
                'department': 'Computer Science',
            },
            {
                'email': 'abigail.bitrus@veritas.edu.ng',
                'first_name': 'Abigail',
                'last_name': 'Bitrus',
                'password': 'VunaStudent2',
                'role': 'student',
                'matric_number': 'VUG/CSC/22/1002',
                'department': 'Computer Science',
            },
            {
                'email': 'lisa.nina@veritas.edu.ng',
                'first_name': 'Lisa',
                'last_name': 'Nina',
                'password': 'VunaStudent3',
                'role': 'student',
                'matric_number': 'VUG/CSC/22/1003',
                'department': 'Computer Science',
            },
            # ── Lecturer ────────────────────────────────────
            {
                'email': 'valentine.nzekah@veritas.edu.ng',
                'first_name': 'Valentine',
                'last_name': 'Nzekah',
                'password': 'VunaLecturer1',
                'role': 'lecturer',
                'staff_id': 'VUNA/STAFF/CSC/001',
                'department': 'Computer Science',
            },
            # ── Admins ──────────────────────────────────────
            {
                'email': 'akpama.joseph@veritas.edu.ng',
                'first_name': 'Akpama',
                'last_name': 'Joseph',
                'password': 'VunaAdmin1',
                'role': 'admin',
                'staff_id': 'VUNA/ADMIN/001',
                'department': 'ICT Department',
                'is_staff': True,
            },
            {
                'email': 'daniel.solomon@veritas.edu.ng',
                'first_name': 'Daniel',
                'last_name': 'Solomon',
                'password': 'VunaAdmin2',
                'role': 'admin',
                'staff_id': 'VUNA/ADMIN/002',
                'department': 'ICT Department',
                'is_staff': True,
            },
        ]

        created_count = 0
        for data in users:
            email = data['email']
            if User.objects.filter(email=email).exists():
                self.stdout.write(f'  Exists: {email}')
                continue

            password = data.pop('password')
            is_staff = data.pop('is_staff', False)
            user = User.objects.create_user(password=password, **data)
            user.is_staff = is_staff
            user.save()
            created_count += 1
            self.stdout.write(self.style.SUCCESS(
                f'  Created: {user.get_full_name()} ({user.role}) — {email}'
            ))

        self.stdout.write('')
        self.stdout.write(self.style.SUCCESS(
            f'Seed complete: {created_count} new users created.'
        ))
        self.stdout.write('')
        self.stdout.write('Login Credentials:')
        self.stdout.write('─' * 55)
        self.stdout.write('  Students:')
        self.stdout.write('    azeezat.lasisi@veritas.edu.ng / VunaStudent1')
        self.stdout.write('    abigail.bitrus@veritas.edu.ng / VunaStudent2')
        self.stdout.write('    lisa.nina@veritas.edu.ng      / VunaStudent3')
        self.stdout.write('  Lecturer:')
        self.stdout.write('    valentine.nzekah@veritas.edu.ng / VunaLecturer1')
        self.stdout.write('  Admins:')
        self.stdout.write('    akpama.joseph@veritas.edu.ng  / VunaAdmin1')
        self.stdout.write('    daniel.solomon@veritas.edu.ng / VunaAdmin2')
        self.stdout.write('─' * 55)
