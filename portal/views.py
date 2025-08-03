from django.contrib.admin import action
from rest_framework.views import APIView
from rest_framework.response import Response
from rest_framework import status
from rest_framework.permissions import BasePermission
from .models import Student, Teacher, AuditLog
from .session import create_session, get_user_id
from .serializers import StudentSerializer
from .helpers import calculate_new_marks
from .utils import verify_password
from django.shortcuts import render

def home(request):
    return render(request, 'portal/index.html')

class CustomAuthPermission(BasePermission):
    def has_permission(self, request, view):
        token = request.COOKIES.get('session_token')
        user_id = get_user_id(token)
        if not user_id:
            return False
        try:
            request.teacher = Teacher.objects.get(id=user_id)
            return True
        except Teacher.DoesNotExist:
            return False

class LoginAPIView(APIView):
    def post(self, request):
        username = request.data.get('username')
        password = request.data.get('password')

        if not username or not password:
            return Response({"error":"Username and password are required"}, status=400)

        try:
            teacher = Teacher.objects.get(username=username)
            if not verify_password(password,teacher.password):
                raise ValueError()
        except (Teacher.DoesNotExist, ValueError):
            return Response({"error":"Invalid Credentials"}, status=401)

        token = create_session(teacher.id)
        response = Response({"message":"Login Successful"})
        response.set_cookie(
            key='session_token',
            value=token,
            httponly=True,
            secure=False,
            samesite='Strict',
            max_age=3600
        )
        return response



class StudentListCreateAPIView(APIView):
    permission_classes = [CustomAuthPermission]

    def get(self, request):
        students = Student.objects.all()
        serializer = StudentSerializer(students, many=True)
        return Response(serializer.data)

    def post(self, request):
        data = request.data
        name = data.get('name')
        subject = data.get('subject')
        marks = data.get('marks')

        
        if not all([name, subject, marks is not None]):
            return Response({'error': 'All fields (name, subject, marks) are required.'}, status=400)

        try:
            marks = int(marks)
            if marks < 0 or marks > 100:
                raise ValueError()
        except (ValueError, TypeError):
            return Response({'error': 'Marks must be an integer between 0 and 100.'}, status=400)

        existing = Student.objects.filter(name=name.strip(), subject=subject.strip()).first()

        if existing:
            new_total = calculate_new_marks(existing.marks, marks)
            if new_total > 100:
                return Response({'error': 'Total marks exceed 100.'}, status=400)

            old_marks = existing.marks
            existing.marks = new_total
            existing.save()

            AuditLog.objects.create(
                teacher=request.teacher,
                action="update",
                student_name=name.strip(),
                subject=subject.strip(),
                old_marks=old_marks,
                new_marks=new_total
            )
        else:
            Student.objects.create(name=name.strip(), subject=subject.strip(), marks=marks)

            AuditLog.objects.create(
                teacher=request.teacher,
                action="insert",
                student_name=name.strip(),
                subject=subject.strip(),
                old_marks=None,
                new_marks=marks
            )

        return Response({"message": "Student record processed successfully."}, status=201)


class StudentUpdateDeleteAPIView(APIView):
    permission_classes = [CustomAuthPermission]

    def put(self, request, pk):
        try:
            student = Student.objects.get(id=pk)
        except Student.DoesNotExist:
            return Response({"error":"Student not found"}, status=404)

        marks = request.data.get('marks')
        try:
            marks = int(marks)
            if marks < 0 or marks > 100:
                raise ValueError()
        except (TypeError, ValueError):
            return Response({"error":"Marks must be an integer between 0 and 100"}, status=400)

        old_marks = student.marks
        student.marks = marks
        student.save()

        AuditLog.objects.create(
            teacher=request.teacher,
            action="update",
            student_name=student.name,
            subject=student.subject,
            old_marks=old_marks,
            new_marks=marks
        )
        return Response({"message": "Marks updated successfully "})

    def delete(self, request, pk):
        try:
            student = Student.objects.get(id=pk)
        except Student.DoesNotExist:
            return Response({"error":"Student not found"}, status=404)

        AuditLog.objects.create(
            teacher=request.teacher,
            action="delete",
            student_name=student.name,
            subject = student.subject,
            old_marks = student.marks
        )
        student.delete()
        return Response({"error":"Student deleted successfully"})