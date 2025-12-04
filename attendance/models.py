from django.db import models
from django.utils import timezone


class Student(models.Model):
    roll_number = models.CharField(max_length=20, unique=True)
    name = models.CharField(max_length=100)
    grade = models.CharField(max_length=10)
    section = models.CharField(max_length=10)
    photo = models.ImageField(upload_to='student_photos/', blank=True, null=True)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        ordering = ['roll_number']

    def __str__(self):
        return f"{self.roll_number} - {self.name}"


class Attendance(models.Model):
    student = models.ForeignKey(Student, on_delete=models.CASCADE, related_name='attendances')
    check_in_time = models.DateTimeField(default=timezone.now)
    check_out_time = models.DateTimeField(null=True, blank=True)
    date = models.DateField(default=timezone.now)
    status = models.CharField(max_length=20, default='present')

    class Meta:
        ordering = ['-check_in_time']
        unique_together = ['student', 'date']

    def __str__(self):
        return f"{self.student.roll_number} - {self.date}"

    def duration(self):
        if self.check_out_time:
            return self.check_out_time - self.check_in_time
        return None
    
    def duration_display(self):
        """Return duration as a formatted string (e.g., '5h 30m')"""
        duration = self.duration()
        if duration:
            total_seconds = int(duration.total_seconds())
            hours = total_seconds // 3600
            minutes = (total_seconds % 3600) // 60
            if hours > 0:
                return f"{hours}h {minutes}m"
            else:
                return f"{minutes}m"
        return "-"

