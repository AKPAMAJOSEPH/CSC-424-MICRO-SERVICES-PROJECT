"""Serializers for Course and Result models with input validation."""
from rest_framework import serializers
from .models import Course, Result


class CourseSerializer(serializers.ModelSerializer):
    """Full course representation."""

    class Meta:
        model = Course
        fields = [
            'id', 'code', 'title', 'credit_units', 'department',
            'semester', 'academic_year', 'lecturer_id', 'created_at',
        ]
        read_only_fields = ['id', 'created_at']

    def validate_code(self, value):
        """Normalize course code to uppercase."""
        return value.upper().strip()

    def validate_academic_year(self, value):
        """Validate format: YYYY/YYYY."""
        import re
        if not re.match(r'^\d{4}/\d{4}$', value):
            raise serializers.ValidationError(
                'Academic year must be in YYYY/YYYY format (e.g. 2025/2026).'
            )
        return value


class ResultCreateSerializer(serializers.ModelSerializer):
    """Serializer for uploading a new result."""

    class Meta:
        model = Result
        fields = [
            'id', 'course', 'student_id', 'student_matric',
            'score', 'grade', 'uploaded_by', 'created_at', 'updated_at',
        ]
        read_only_fields = ['id', 'grade', 'uploaded_by', 'created_at', 'updated_at']

    def validate_score(self, value):
        if value < 0 or value > 100:
            raise serializers.ValidationError('Score must be between 0 and 100.')
        return value

    def validate_student_matric(self, value):
        return value.strip().upper()


class ResultUpdateSerializer(serializers.ModelSerializer):
    """Serializer for editing an existing result (score only)."""

    class Meta:
        model = Result
        fields = ['score', 'grade', 'updated_at']
        read_only_fields = ['grade', 'updated_at']

    def validate_score(self, value):
        if value < 0 or value > 100:
            raise serializers.ValidationError('Score must be between 0 and 100.')
        return value


class ResultDetailSerializer(serializers.ModelSerializer):
    """Full result representation including course details."""
    course_code = serializers.CharField(source='course.code', read_only=True)
    course_title = serializers.CharField(source='course.title', read_only=True)
    credit_units = serializers.IntegerField(source='course.credit_units', read_only=True)

    class Meta:
        model = Result
        fields = [
            'id', 'course', 'course_code', 'course_title', 'credit_units',
            'student_id', 'student_matric', 'score', 'grade',
            'uploaded_by', 'created_at', 'updated_at',
        ]
        read_only_fields = fields


class BulkResultSerializer(serializers.Serializer):
    """Serializer for bulk result upload."""
    results = ResultCreateSerializer(many=True)

    def validate_results(self, value):
        if not value:
            raise serializers.ValidationError('At least one result is required.')
        if len(value) > 200:
            raise serializers.ValidationError('Maximum 200 results per batch.')
        return value
