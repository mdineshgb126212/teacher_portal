from django.shortcuts import render
from rest_framework.views import APIView
from rest_framework.response import Response
from rest_framework.permissions import BasePermission
from .models import Teacher, Student, AuditLog
from .utils import verify_password
from .session import create_session, get_user_id
from .serializers import StudentSerializer
from .helpers import calculate_new_marks


# Renders the login page
def index_view(request):
    return render(request, "login.html")


# Renders the main dashboard after login
def dashboard_view(request):
    return render(request, "dashboard.html")


# Checks if the request has a valid session token
class IsAuthenticated(BasePermission):
    def has_permission(self, request, view):
        token = request.COOKIES.get("session_token")
        user_id = get_user_id(token)
        if not user_id:
            return False
        try:
            request.teacher = Teacher.objects.get(id=user_id)
            return True
        except Teacher.DoesNotExist:
            return False


class LoginView(APIView):
    def post(self, request):
        username = request.data.get("username")
        password = request.data.get("password")

        if not username or not password:
            return Response({"error": "Both fields required"}, status=400)

        try:
            teacher = Teacher.objects.get(username=username)
            if not verify_password(password, teacher.password):
                raise ValueError("Wrong password")
        except (Teacher.DoesNotExist, ValueError):
            return Response({"error": "Invalid credentials"}, status=401)

        session_token = create_session(teacher.id)
        resp = Response({"message": "Login successful"})
        resp.set_cookie(
            "session_token",
            session_token,
            httponly=True,
            max_age=3600,
            secure=False,
            samesite="Strict"
        )
        return resp


class StudentListCreateView(APIView):
    permission_classes = [IsAuthenticated]

    def get(self, request):
        students = Student.objects.all()
        serialized = StudentSerializer(students, many=True)
        return Response(serialized.data)

    def post(self, request):
        data = request.data
        name = data.get("name", "").strip()
        subject = data.get("subject", "").strip()
        marks = data.get("marks")

        if not (name and subject and marks is not None):
            return Response({"error": "All fields are required"}, status=400)

        try:
            marks = int(marks)
            if marks < 0 or marks > 100:
                return Response({"error": "Marks must be between 0 and 100"}, status=400)
        except Exception:
            return Response({"error": "Marks must be a number"}, status=400)

        existing_student = Student.objects.filter(name=name, subject=subject).first()

        if existing_student:
            updated_marks = calculate_new_marks(existing_student.marks, marks)
            if updated_marks > 100:
                return Response({"error": "Total marks can't exceed 100"}, status=400)

            AuditLog.objects.create(
                teacher=request.teacher,
                action="update",
                student_name=name,
                subject=subject,
                old_marks=existing_student.marks,
                new_marks=updated_marks
            )

            existing_student.marks = updated_marks
            existing_student.save()
        else:
            Student.objects.create(name=name, subject=subject, marks=marks)

            AuditLog.objects.create(
                teacher=request.teacher,
                action="insert",
                student_name=name,
                subject=subject,
                old_marks=None,
                new_marks=marks
            )

        return Response({"message": "Student processed"}, status=201)


class StudentUpdateDeleteView(APIView):
    permission_classes = [IsAuthenticated]

    def put(self, request, pk):
        try:
            student = Student.objects.get(id=pk)
        except Student.DoesNotExist:
            return Response({"error": "Student not found"}, status=404)

        try:
            marks = int(request.data.get("marks"))
            if marks < 0 or marks > 100:
                return Response({"error": "Marks should be between 0 and 100"}, status=400)
        except (TypeError, ValueError):
            return Response({"error": "Marks must be a valid integer"}, status=400)

        prev_marks = student.marks
        student.marks = marks
        student.save()

        AuditLog.objects.create(
            teacher=request.teacher,
            action="update",
            student_name=student.name,
            subject=student.subject,
            old_marks=prev_marks,
            new_marks=marks
        )

        return Response({"message": "Student updated successfully"})

    def delete(self, request, pk):
        try:
            student = Student.objects.get(id=pk)
        except Student.DoesNotExist:
            return Response({"error": "Student not found"}, status=404)

        AuditLog.objects.create(
            teacher=request.teacher,
            action="delete",
            student_name=student.name,
            subject=student.subject,
            old_marks=student.marks,
            new_marks=None
        )

        student.delete()
        return Response({"message": "Student deleted"})
