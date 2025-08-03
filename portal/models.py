from django.db import models

class Teacher(models.Model):
    username = models.CharField(max_length=100, unique=True)
    password = models.CharField(max_length=128)

    def __str__(self):
        return self.username

class Student(models.Model):
    name = models.CharField(max_length=100)
    subject = models.CharField(max_length=100)
    marks = models.PositiveIntegerField()

    class Meta:
        unique_together = ('name', 'subject')

class AuditLog(models.Model):
    teacher = models.ForeignKey(Teacher, on_delete=models.CASCADE)
    action = models.CharField(max_length=50)
    student_name = models.CharField(max_length=100)
    subject = models.CharField(max_length=100)
    old_marks = models.IntegerField(null=True)
    new_marks = models.IntegerField(null=True)
    timestamp = models.DateTimeField(auto_now_add=True)
