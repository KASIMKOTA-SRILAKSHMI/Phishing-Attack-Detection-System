# mainapp/views.py

from django.shortcuts import render, redirect
from django.contrib import messages
from django.contrib.auth.hashers import make_password, check_password
from django.core.mail import send_mail
from django.conf import settings
from mainapp.models import UserModel
import random
from .models import Contact_Us
import ssl
import urllib.parse
import urllib.request

# ------------------------
# Static Pages
# ------------------------
def index_view(request):
    return render(request, "main/index.html")

def about_view(request):
    return render(request, "main/about.html")

def adminlogin_view(request):
    return render(request, "main/admin_login.html")

def contact_view(request):
    if request.method == "POST":
        name = request.POST.get("name")
        email = request.POST.get("email")
        phone = request.POST.get("phone")
        message = request.POST.get("message")
        if not name or not email or not phone or not message:  # include subject
            messages.warning(request, "Enter all the fields to continue")
            return render(request, 'main/contact.html')
        Contact_Us.objects.create(
            Full_Name=name, 
            Email_Address=email, 
            Phone=phone, 
            Message=message
        )
        messages.success(request, "Your message has been submitted successfully.")
        # Optional: redirect after success to avoid resubmit
        return redirect('contact')  # or whatever your url name is
    return render(request, 'main/contact.html')

# ------------------------
# Registration
# ------------------------
def register_view(request):
    if request.method == "POST":
        name = request.POST.get("name")
        email = request.POST.get("email")
        age = request.POST.get("age")
        phone = request.POST.get("phone")
        address = request.POST.get("address")
        password = request.POST.get("password")
        image = request.FILES.get("image")

        # Check duplicate email
        if UserModel.objects.filter(user_email=email).exists():
            messages.error(request, "Email already registered.")
            return redirect("register")

        # Save user but OTP not verified yet
        user = UserModel.objects.create(
            user_name=name,
            user_email=email,
            user_age=age,
            user_contact=phone,
            user_address=address,
            user_password=make_password(password),  # hash password
            user_image=image,
            Otp_Status="pending",
            User_Status="pending"
        )

        # Generate OTP
        otp = str(random.randint(100000, 999999))

        # Store in session
        request.session["otp"] = otp
        request.session["otp_email"] = email

        # Send OTP to email
        send_mail(
            "Your OTP Code",
            f"Your OTP code is {otp}",
            settings.DEFAULT_FROM_EMAIL,
            [email],
            fail_silently=False,
        )

        messages.success(request, "OTP sent to your email. Please verify.")
        return redirect("otp_verify", email=email)

    return render(request, "main/register.html")


# ------------------------
# OTP Verification
# ------------------------
def otp_verify(request, email):
    session_otp = request.session.get("otp")
    session_email = request.session.get("otp_email")

    if not session_otp or session_email != email:
        messages.error(request, "Session expired. Please register again.")
        return redirect("register")

    if request.method == "POST":
        # Resend OTP
        if "resend" in request.POST:
            import random
            otp = str(random.randint(100000, 999999))
            request.session["otp"] = otp  # overwrite

            from django.core.mail import send_mail
            from django.conf import settings
            send_mail(
                "Your New OTP Code",
                f"Your new OTP code is {otp}",
                settings.DEFAULT_FROM_EMAIL,
                [email],
                fail_silently=False,
            )

            messages.info(request, "A new OTP has been sent to your email.")
            return redirect("otp_verify", email=email)

        # Verify OTP
        entered_otp = request.POST.get("otp")
        if entered_otp == session_otp:
            user = UserModel.objects.get(user_email=email)
            user.Otp_Status = "verified"
              # ✅ allow login after OTP
            user.save()

            # Clear OTP from session
            del request.session["otp"]
            del request.session["otp_email"]

            messages.success(request, "Account verified successfully! You can login now.")
            return redirect("login")
        else:
            messages.error(request, "Invalid OTP. Try again.")

    return render(request, "main/otp_verify.html", {"email": email})


# ------------------------
# User Login
# ------------------------
def login_view(req):
    if req.method == "POST":
        user_email = req.POST.get("email")
        user_password = req.POST.get("password")

        if not user_email or not user_password:
            messages.warning(req, "Enter all the fields to continue")
            return render(req, "main/login.html")

        try:
            user_data = UserModel.objects.filter(user_email=user_email).first()

            if not user_data:
                messages.error(req, "User does not exist")
                return redirect("login")

            # Check password
            if not check_password(user_password, user_data.user_password):
                messages.error(req, "Incorrect password")
                return redirect("login")

            # OTP verification check
            if user_data.Otp_Status != "verified":
                messages.warning(req, "Please verify OTP before login.")
                return redirect("otp_verify", email=user_email)

            # Admin approval check
            if user_data.User_Status != "accepted":
                if user_data.User_Status == "pending":
                    messages.info(req, "Your status is pending. Wait for admin approval.")
                elif user_data.User_Status == "removed":
                    messages.info(req, "Your account has been suspended.")
                return redirect("login")

            # Success: store session
            req.session["user_id"] = user_data.user_id
            user_data.No_Of_Times_Login += 1
            user_data.save()

            messages.success(req, "Login successful.")
            return redirect("user-dashboard")

        except Exception as e:
            print("Login error:", e)
            messages.error(req, "An error occurred. Please try again later.")
            return redirect("login")

    return render(req, "main/login.html")
def adminlogin_view(req):
    admin_name = "admin"
    admin_pwd = "admin"
    if req.method == "POST":
        admin_n = req.POST.get("username")
        admin_p = req.POST.get("password")
        if not admin_n or not admin_p:
            messages.warning(req, "Enter all the fields to continue")
            return render(req, 'main/admin_login.html')
        if admin_n == admin_name and admin_p == admin_pwd:
            messages.success(req, "You are logged in..")
            return redirect("admin_dash")
        else:
            messages.error(req, "You are trying to login with wrong details..")
            return redirect("admin_login")
    return render(req,"main/admin_login.html")

def sendSMS(user, otp, mobile):
    data = urllib.parse.urlencode(
        {
            "username": "Codebook",
            "apikey": "6876b58478ee6ece5fad",
            "mobile": mobile,
            "message": f"Hello {user}, your OTP for account activation is {otp}. This message is generated from https://www.codebook.in server. Thank you",
            "senderid": "CODEBK",
        }
    )
    data = data.encode("utf-8")
    # Disable SSL certificate verification
    context = ssl._create_unverified_context()
    request = urllib.request.Request("https://smslogin.co/v3/api.php?")
    f = urllib.request.urlopen(request, data, context=context)
    return f.read()




