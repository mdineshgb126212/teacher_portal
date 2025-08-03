from rest_framework import serializers
from .models import Student

class StudentSerializer(serializers.ModelSerializer):
    class Meta:
        model =Student
        fields = ['id','name','subject','marks']

    def validate_marks(self, value):
        if value < 0 or value > 100:
            serializers.ValidationError("Marks must be between 0 and 100")
        return value