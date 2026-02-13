import random
import string
from datetime import datetime

from django.shortcuts import render, redirect
from django.http import HttpResponse
from django.core.mail import send_mail
from django.conf import settings
from django.contrib.auth.hashers import make_password, check_password
from django.core.validators import validate_email
from django.core.exceptions import ValidationError

from reportlab.platypus import SimpleDocTemplate, Paragraph, Spacer
from reportlab.lib.styles import ParagraphStyle, getSampleStyleSheet
from reportlab.lib import colors
from reportlab.lib.units import inch
from reportlab.lib.pagesizes import A4
from reportlab.lib.enums import TA_CENTER

from .models import User
from reportlab.platypus import Image
import os
from django.conf import settings


# ---------------------------------
# 🔐 Random Password Generator
# ---------------------------------

def generate_password():
    return ''.join(random.choices(
        string.ascii_letters + string.digits + "@#$", k=8
    ))


# ---------------------------------
# 🏠 HOME VIEW
# ---------------------------------

def home_view(request):
    return render(request, "myapp/home.html")


# ---------------------------------
# 📝 REGISTER VIEW
# ---------------------------------

def register_view(request):
    if request.method == "POST":

        full_name = request.POST.get("full_name", "").strip()
        email = request.POST.get("email", "").strip()

        try:
            validate_email(email)
        except ValidationError:
            return render(request, "myapp/register.html", {
                "error": "Enter valid email address"
            })

        password = generate_password()

        # Save user with full name
        User.objects.create(
            full_name=full_name,
            email=email,
            password=make_password(password)
        )

        send_mail(
            subject="Online Exam Login Details",
            message=f"""
Welcome to Online Exam Portal

Name: {full_name}
Email: {email}
Password: {password}

Login:
http://127.0.0.1:8000/login/
""",
            from_email=settings.DEFAULT_FROM_EMAIL,
            recipient_list=[email],
            fail_silently=False,
        )

        return redirect('login')

    return render(request, "myapp/register.html")

# ---------------------------------
# 🔑 LOGIN VIEW
# ---------------------------------

def login_view(request):
    if request.method == "POST":
        email = request.POST.get("email", "").strip()
        password = request.POST.get("password", "").strip()

        # Get latest account for that email
        user = User.objects.filter(email=email).order_by('-id').first()

        if user and check_password(password, user.password):
            request.session['user_id'] = user.id
            return redirect('exam')
        else:
            return render(request, "myapp/login.html", {
                "error": "Invalid Email or Password"
            })

    return render(request, "myapp/login.html")


# ---------------------------------
# 🧪 EXAM VIEW
# ---------------------------------
def exam_view(request):

    if not request.session.get('user_id'):
        return redirect('login')

    questions = [
        {"id": 1, "question": "Which keyword defines a function in Python?",
         "options": ["func", "define", "def", "function"]},

        {"id": 2, "question": "What is len('Python')?",
         "options": ["5", "6", "7", "Error"]},

        {"id": 3, "question": "Which data type is mutable?",
         "options": ["tuple", "string", "list", "int"]},

        {"id": 4, "question": "Which symbol is used for comments in Python?",
         "options": ["//", "#", "/* */", "--"]},

        {"id": 5, "question": "What is the output of 2 ** 3?",
         "options": ["6", "8", "9", "5"]},

        {"id": 6, "question": "Which function is used to display output?",
         "options": ["echo()", "print()", "display()", "output()"]},

        {"id": 7, "question": "Which keyword is used for loop in Python?",
         "options": ["loop", "for", "iterate", "repeat"]},

        {"id": 8, "question": "Which of the following is a tuple?",
         "options": ["[1,2,3]", "{1,2,3}", "(1,2,3)", "None"]},

        {"id": 9, "question": "Which operator is used for floor division?",
         "options": ["/", "//", "%", "**"]},

        {"id": 10, "question": "What is the correct file extension of Python?",
         "options": [".pt", ".pyt", ".py", ".python"]},

        {"id": 11, "question": "Which keyword is used for conditional statement?",
         "options": ["if", "when", "check", "case"]},

        {"id": 12, "question": "Which data type is used to store True/False?",
         "options": ["int", "bool", "str", "float"]},

        {"id": 13, "question": "Which function converts string to integer?",
         "options": ["str()", "int()", "float()", "bool()"]},

        {"id": 14, "question": "Which method adds an item to list?",
         "options": ["add()", "insert()", "append()", "push()"]},

        {"id": 15, "question": "Which keyword is used to handle exceptions?",
         "options": ["catch", "try", "error", "handle"]},
    ]

    answers = {
        "1": "def",
        "2": "6",
        "3": "list",
        "4": "#",
        "5": "8",
        "6": "print()",
        "7": "for",
        "8": "(1,2,3)",
        "9": "//",
        "10": ".py",
        "11": "if",
        "12": "bool",
        "13": "int()",
        "14": "append()",
        "15": "try",
    }

    if request.method == "POST":

        score = 0

        for q_id, correct_answer in answers.items():
            selected_answer = request.POST.get(f"q{q_id}")

            if selected_answer == correct_answer:
                score += 1

        request.session['score'] = score
        request.session['total'] = len(questions)

        return redirect('exam_finished')

    return render(request, "myapp/exam.html", {"questions": questions})

# ---------------------------------
# ✅ EXAM FINISHED VIEW
# ---------------------------------
def exam_finished_view(request):
    score = request.session.get('score', 0)
    total = request.session.get('total', 0)

    percentage = (score / total) * 100 if total > 0 else 0

    # ✅ Add pass/fail logic
    if percentage >= 40:   # change 40 to your required pass mark
        status = "PASS"
    else:
        status = "FAIL"

    return render(request, "myapp/exam_finished.html", {
        "score": score,
        "total": total,
        "percentage": round(percentage, 2),
        "status": status   # ✅ send status to template
    })





# ---------------------------------
# 📄 CERTIFICATE GENERATION
# ---------------------------------

# ---------------------------------
# 📄 CERTIFICATE GENERATION
# ---------------------------------

def generate_certificate(request):

    if not request.session.get('user_id'):
        return redirect('login')

    user_id = request.session.get('user_id')
    user = User.objects.get(id=user_id)

    score = request.session.get('score', 0)
    total = request.session.get('total', 0)

    percentage = (score / total) * 100 if total > 0 else 0

    if percentage < 40:
        return HttpResponse("Sorry! You did not pass the exam.")

    response = HttpResponse(content_type='application/pdf')
    response['Content-Disposition'] = 'attachment; filename="Professional_Certificate.pdf"'

    from reportlab.pdfgen import canvas
    from reportlab.lib.pagesizes import A4
    from reportlab.lib.units import inch

    p = canvas.Canvas(response, pagesize=A4)
    width, height = A4

    # ---------------------------
    # 🟦 Border
    # ---------------------------
    p.setStrokeColor(colors.darkblue)
    p.setLineWidth(4)
    p.rect(30, 30, width - 60, height - 60)

    # ---------------------------
    # 🏆 Title
    # ---------------------------
    p.setFont("Helvetica-Bold", 30)
    p.setFillColor(colors.darkblue)
    p.drawCentredString(width / 2, height - 120, "CERTIFICATE OF COMPLETION")

    # ---------------------------
    # 📜 Subtitle
    # ---------------------------
    p.setFont("Helvetica", 16)
    p.setFillColor(colors.black)
    p.drawCentredString(width / 2, height - 180, "This is to proudly certify that")
# ---------------------------
# 👤 Candidate Name
# ---------------------------
    p.setFont("Helvetica-Bold", 26)
    p.setFillColor(colors.darkblue)

    candidate_name = user.full_name or user.email
    p.drawCentredString(width / 2, height - 230, candidate_name.upper())


    # ---------------------------
    # 📘 Description
    # ---------------------------
    p.setFont("Helvetica", 16)
    p.setFillColor(colors.black)
    p.drawCentredString(
        width / 2,
        height - 280,
        "has successfully completed the Python Examination"
    )

    p.drawCentredString(
        width / 2,
        height - 310,
        f"with a score of {score} / {total} ({round(percentage,2)}%)"
    )

    # ---------------------------
    # 📅 Date
    # ---------------------------
    p.setFont("Helvetica", 14)
    p.drawString(80, 100, f"Date: {datetime.now().strftime('%d %B %Y')}")

    # ---------------------------
    # 🆔 Certificate ID
    # ---------------------------
    certificate_id = f"CERT-{user.id}-{datetime.now().strftime('%Y%m%d')}"
    p.drawRightString(width - 80, 100, f"Certificate ID: {certificate_id}")

    # ---------------------------
    # ✍ Signature
    # ---------------------------
    signature_path = os.path.join(
        settings.BASE_DIR,
        'myapp',
        'static',
        'images',
        'signature.png'
    )

    if os.path.exists(signature_path):
        p.drawImage(signature_path, width/2 - 80, 140, width=160, height=60)

    p.setFont("Helvetica", 12)
    p.drawCentredString(width / 2, 130, "Authorized Signature")

    p.showPage()
    p.save()

    return response


# ---------------------------------
# 🧑‍💼 ADMIN VIEW
# ---------------------------------

def admin_view(request):
    return render(request, 'myapp/admin.html')