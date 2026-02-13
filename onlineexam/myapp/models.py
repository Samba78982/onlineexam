from django.db import models

from django.db import models


class User(models.Model):
    full_name = models.CharField(max_length=200, null=True, blank=True)
    email = models.EmailField()   # ✅ NOT unique
    password = models.CharField(max_length=200)

    def __str__(self):
        return self.full_name if self.full_name else self.email
    






class Exam(models.Model):
    title = models.CharField(max_length=200)
    description = models.TextField()

    def __str__(self):
        return self.title


class Question(models.Model):
    exam = models.ForeignKey(Exam, on_delete=models.CASCADE)
    text = models.CharField(max_length=500)
    option1 = models.CharField(max_length=200)
    option2 = models.CharField(max_length=200)
    option3 = models.CharField(max_length=200)
    option4 = models.CharField(max_length=200)
    correct_answer = models.CharField(max_length=200)

    def __str__(self):
        return self.text

