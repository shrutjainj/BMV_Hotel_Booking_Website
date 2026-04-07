from django.shortcuts import render, get_object_or_404, redirect
from django.core.mail import send_mail
from django.conf import settings
from .models import Booking
from .models import Room
from django.contrib.auth import authenticate, login, get_user_model
from django.core.signing import TimestampSigner, BadSignature, SignatureExpired
from django.urls import reverse
from django.db.models import Q
from .forms import BookingForms, SignupForm

def home(request):
    rooms = Room.objects.all()[:3]
    return render(request, 'paged/home.html', {"rooms": rooms})

def about(request):
    return render(request, 'paged/about.html')

User = get_user_model()
signer = TimestampSigner()

def signup(request):
    if request.method == "POST":
        form = SignupForm(request.POST)
        if form.is_valid():
            email = form.cleaned_data['email']
            username = form.cleaned_data['username']
            password = form.cleaned_data['password']
            user = User.objects.create_user(email=email, username=username, password=password, is_active=False)
            token = signer.sign(user.pk)
            verify_url = request.build_absolute_url(reverse('verify_email') + f'?token={token}')
            send_mail(
                subject='Verify your gamil email identy',
                message=f'Click ve:{verify_url}',
                from_email=settings.DEFAULT_FROM_EMAIL,
                recipient_list=[email],
                fail_silently=False,
            )
            return render(request, 'core/signup_sent.html')
        
        else:
            form = SignupForm()
        
        return render(request, 'core/signu.html', {'form':form})
    
def verify_email(request):
    token = request.GET.get('token')
    try:
        user_pk = signer.unsign(token, max_age=60*60*24) # 1 day validity
    except SignatureExpired:
        return render(request, 'core/verify_failed.html', {'reason': 'expired'})
    except BadSignature:
        return render(request, 'core/verify_failed.html', {'reason': 'badsignature'})
    try:
        user = User.objects.get(pk=user_pk)
    except User.DoesNotExist:
        return render(request, 'core/verify_failed.html', {'reason': 'no_userad'})
    user.is_active = True
    user.save()
    login(request, user)
    return redirect('home')

def room_list(request):
    search = request.GET.get("search", "")
    if search:
        rooms = Room.objects.filter(
            Q(title__icontains=search) |
            Q(description__icontains=search) |
            Q(price__icontains=search)
        )
    else:
        rooms = Room.objects.all()
    return render(request, 'paged/rooms.html', {"rooms": rooms})

def room_detail(request, id):
    room = get_object_or_404(Room, id=id)
    return render(request, "paged/room_detail.html", {"room":room})

def booking(request):
    room_id = request.GET.get("room")
    room = get_object_or_404(Room, id=room_id)

    if request.method == "POST":
        form = BookingForms(request.POST)
        if form.is_valid():
            booking = form.save(commit=False)
            booking.room = room
            # date validation
            if booking.check_out < booking.check_in:
                form.add_error("check_out", "Check-out must be after check-in.")
            else:
                booking.save()
                return redirect("success")
            subject = "New Room Booking above successfuly"
            message = f"""
            New Booking Recieved:
            Name: {booking.name}
            Email: {booking.email}
            Phone: {booking.phone}
            Room: {booking.room.title}
            Check-in: {booking.check_in}
            Check_out: {booking.check_out}"""
            
            send_mail(
                subject,
                message,
                settings.EMAIL_HOST_USER, # From
                ["shrutjain432@gmail.com"], # Admin Email
                fail_silently=False,
            )

    else:
        form = BookingForms()
        
    return render(request, "paged/booking.html", {"form": form, "room": room})

def success(request):
    return render(request, "success.html")