from rest_framework import serializers
from .models import Course, Enrollment

class CourseSerializer(serializers.ModelSerializer):
    class Meta:
        model = Course
        fields = ['id','title','description','created_at','updated_at']
        read_only_fields = ["id", "created_at", "updated_at"]

class EnrollmentSerializer(serializers.ModelSerializer):
    class Meta:
        model = Enrollment
        fields = ['id','user','course','created_at']
        read_only_fields = ['created_at']
