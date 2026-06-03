"""
Result Management API Views.

RBAC Rules:
    Student  -> GET own results only
    Lecturer -> POST/PUT results for their courses
    Admin    -> Full CRUD on all records

Endpoints:
    GET    /api/courses/                - List courses (filtered by role)
    POST   /api/courses/               - Create course (Lecturer/Admin)
    GET    /api/courses/<id>/           - Course detail
    PUT    /api/courses/<id>/           - Update course (Lecturer/Admin)
    DELETE /api/courses/<id>/           - Delete course (Admin only)

    GET    /api/results/               - List results (filtered by role)
    POST   /api/results/               - Upload result (Lecturer/Admin)
    POST   /api/results/bulk/          - Bulk upload results (Lecturer/Admin)
    GET    /api/results/<id>/          - Result detail
    PUT    /api/results/<id>/          - Edit result (Lecturer/Admin)
    DELETE /api/results/<id>/          - Delete result (Admin only)
    GET    /api/results/student/<id>/  - Student's results (Student self / Admin)
"""
from rest_framework import status
from rest_framework.permissions import IsAuthenticated, AllowAny
from rest_framework.response import Response
from rest_framework.views import APIView

from .models import Course, Result
from .permissions import IsLecturerOrAdmin, IsAdmin, CanManageResults
from .serializers import (
    CourseSerializer,
    ResultCreateSerializer,
    ResultUpdateSerializer,
    ResultDetailSerializer,
    BulkResultSerializer,
)


# ── Course Views ────────────────────────────────────────────

class CourseListCreateView(APIView):
    """
    GET  /api/courses/  - All authenticated users can list courses
    POST /api/courses/  - Lecturers and admins can create courses
    """

    def get_permissions(self):
        if self.request.method == 'POST':
            return [IsAuthenticated(), IsLecturerOrAdmin()]
        return [IsAuthenticated()]

    def get(self, request):
        courses = Course.objects.all()
        # Lecturers see only their assigned courses
        if request.user.role == 'lecturer':
            courses = courses.filter(lecturer_id=request.user.id)
        serializer = CourseSerializer(courses, many=True)
        return Response(
            {'success': True, 'count': len(serializer.data), 'data': serializer.data}
        )

    def post(self, request):
        serializer = CourseSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        # Auto-assign lecturer_id if the user is a lecturer
        if request.user.role == 'lecturer':
            serializer.save(lecturer_id=request.user.id)
        else:
            serializer.save()
        return Response(
            {'success': True, 'message': 'Course created.', 'data': serializer.data},
            status=status.HTTP_201_CREATED,
        )


class CourseDetailView(APIView):
    """
    GET    /api/courses/<id>/
    PUT    /api/courses/<id>/  - Lecturer (own) / Admin
    DELETE /api/courses/<id>/  - Admin only
    """

    def get_permissions(self):
        if self.request.method == 'DELETE':
            return [IsAuthenticated(), IsAdmin()]
        if self.request.method == 'PUT':
            return [IsAuthenticated(), IsLecturerOrAdmin()]
        return [IsAuthenticated()]

    def get_object(self, pk):
        try:
            return Course.objects.get(pk=pk)
        except Course.DoesNotExist:
            return None

    def get(self, request, pk):
        course = self.get_object(pk)
        if not course:
            return Response(
                {'success': False, 'errors': {'detail': 'Course not found.'}},
                status=status.HTTP_404_NOT_FOUND,
            )
        return Response({'success': True, 'data': CourseSerializer(course).data})

    def put(self, request, pk):
        course = self.get_object(pk)
        if not course:
            return Response(
                {'success': False, 'errors': {'detail': 'Course not found.'}},
                status=status.HTTP_404_NOT_FOUND,
            )
        # Lecturers can only edit their own courses
        if request.user.role == 'lecturer' and course.lecturer_id != request.user.id:
            return Response(
                {'success': False, 'errors': {'detail': 'Not authorized for this course.'}},
                status=status.HTTP_403_FORBIDDEN,
            )
        serializer = CourseSerializer(course, data=request.data, partial=True)
        serializer.is_valid(raise_exception=True)
        serializer.save()
        return Response({'success': True, 'data': serializer.data})

    def delete(self, request, pk):
        course = self.get_object(pk)
        if not course:
            return Response(
                {'success': False, 'errors': {'detail': 'Course not found.'}},
                status=status.HTTP_404_NOT_FOUND,
            )
        course.delete()
        return Response(
            {'success': True, 'message': 'Course deleted.'},
            status=status.HTTP_200_OK,
        )


# ── Result Views ────────────────────────────────────────────

class ResultListCreateView(APIView):
    """
    GET  /api/results/  - Students see own; Lecturers see their courses; Admin sees all
    POST /api/results/  - Lecturers and admins upload results
    """

    def get_permissions(self):
        if self.request.method == 'POST':
            return [IsAuthenticated(), IsLecturerOrAdmin()]
        return [IsAuthenticated()]

    def get(self, request):
        role = request.user.role

        if role == 'student':
            results = Result.objects.filter(
                student_id=request.user.id
            ).select_related('course')
        elif role == 'lecturer':
            results = Result.objects.filter(
                course__lecturer_id=request.user.id
            ).select_related('course')
        else:  # admin
            results = Result.objects.all().select_related('course')

        serializer = ResultDetailSerializer(results, many=True)
        return Response(
            {'success': True, 'count': len(serializer.data), 'data': serializer.data}
        )

    def post(self, request):
        serializer = ResultCreateSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)

        course = serializer.validated_data['course']

        # Lecturers can only upload results for their courses
        if request.user.role == 'lecturer' and course.lecturer_id != request.user.id:
            return Response(
                {'success': False, 'errors': {'detail': 'Not authorized for this course.'}},
                status=status.HTTP_403_FORBIDDEN,
            )

        serializer.save(uploaded_by=request.user.id)
        return Response(
            {'success': True, 'message': 'Result uploaded.', 'data': serializer.data},
            status=status.HTTP_201_CREATED,
        )


class ResultBulkUploadView(APIView):
    """
    POST /api/results/bulk/  - Bulk upload results (Lecturer/Admin)
    Accepts: { "results": [ {course, student_id, student_matric, score}, ... ] }
    """
    permission_classes = [IsAuthenticated, IsLecturerOrAdmin]

    def post(self, request):
        serializer = BulkResultSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)

        created = []
        errors = []

        for idx, result_data in enumerate(serializer.validated_data['results']):
            course = result_data['course']
            if request.user.role == 'lecturer' and course.lecturer_id != request.user.id:
                errors.append({
                    'index': idx,
                    'error': f'Not authorized for course {course.code}.'
                })
                continue

            try:
                result = Result.objects.create(
                    uploaded_by=request.user.id, **result_data
                )
                created.append(ResultDetailSerializer(result).data)
            except Exception as e:
                errors.append({'index': idx, 'error': str(e)})

        return Response(
            {
                'success': True,
                'message': f'{len(created)} results uploaded.',
                'created': created,
                'errors': errors,
            },
            status=status.HTTP_201_CREATED,
        )


class ResultDetailView(APIView):
    """
    GET    /api/results/<id>/
    PUT    /api/results/<id>/  - Edit score (Lecturer own / Admin)
    DELETE /api/results/<id>/  - Admin only
    """

    def get_permissions(self):
        if self.request.method == 'DELETE':
            return [IsAuthenticated(), IsAdmin()]
        if self.request.method == 'PUT':
            return [IsAuthenticated(), IsLecturerOrAdmin()]
        return [IsAuthenticated()]

    def get_object(self, pk):
        try:
            return Result.objects.select_related('course').get(pk=pk)
        except Result.DoesNotExist:
            return None

    def get(self, request, pk):
        result = self.get_object(pk)
        if not result:
            return Response(
                {'success': False, 'errors': {'detail': 'Result not found.'}},
                status=status.HTTP_404_NOT_FOUND,
            )
        # Students can only view their own results
        if request.user.role == 'student' and result.student_id != request.user.id:
            return Response(
                {'success': False, 'errors': {'detail': 'Access denied.'}},
                status=status.HTTP_403_FORBIDDEN,
            )
        return Response(
            {'success': True, 'data': ResultDetailSerializer(result).data}
        )

    def put(self, request, pk):
        result = self.get_object(pk)
        if not result:
            return Response(
                {'success': False, 'errors': {'detail': 'Result not found.'}},
                status=status.HTTP_404_NOT_FOUND,
            )
        if request.user.role == 'lecturer' and result.course.lecturer_id != request.user.id:
            return Response(
                {'success': False, 'errors': {'detail': 'Not authorized for this course.'}},
                status=status.HTTP_403_FORBIDDEN,
            )
        serializer = ResultUpdateSerializer(result, data=request.data, partial=True)
        serializer.is_valid(raise_exception=True)
        serializer.save()
        return Response(
            {'success': True, 'data': ResultDetailSerializer(result).data}
        )

    def delete(self, request, pk):
        result = self.get_object(pk)
        if not result:
            return Response(
                {'success': False, 'errors': {'detail': 'Result not found.'}},
                status=status.HTTP_404_NOT_FOUND,
            )
        result.delete()
        return Response(
            {'success': True, 'message': 'Result deleted.'},
            status=status.HTTP_200_OK,
        )


class StudentResultsView(APIView):
    """
    GET /api/results/student/<student_id>/
    Students can only view their own. Admins can view any student.
    """
    permission_classes = [IsAuthenticated]

    def get(self, request, student_id):
        # Students can only access their own results
        if request.user.role == 'student' and request.user.id != student_id:
            return Response(
                {'success': False, 'errors': {'detail': 'Access denied.'}},
                status=status.HTTP_403_FORBIDDEN,
            )

        results = Result.objects.filter(
            student_id=student_id
        ).select_related('course')

        serializer = ResultDetailSerializer(results, many=True)

        # Calculate GPA
        total_points = 0
        total_credits = 0
        grade_points = {'A': 5.0, 'B': 4.0, 'C': 3.0, 'D': 2.0, 'E': 1.0, 'F': 0.0}

        for result in results:
            gp = grade_points.get(result.grade, 0)
            cu = result.course.credit_units
            total_points += gp * cu
            total_credits += cu

        gpa = round(total_points / total_credits, 2) if total_credits > 0 else 0.0

        return Response({
            'success': True,
            'count': len(serializer.data),
            'gpa': gpa,
            'total_credit_units': total_credits,
            'data': serializer.data,
        })


class ServiceHealthView(APIView):
    """GET /api/health/ - Health check."""
    permission_classes = [AllowAny]

    def get(self, request):
        return Response(
            {'status': 'healthy', 'service': 'result_service'},
            status=status.HTTP_200_OK,
        )
