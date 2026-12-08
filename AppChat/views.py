from django.shortcuts import render
from django.shortcuts import render, redirect
from .models import Message
from django.http import JsonResponse
from django.shortcuts import get_object_or_404, render
from django.contrib.auth.models import User
from django.contrib.auth import login, logout
from django.core.files.storage import default_storage
from django.views.decorators.csrf import csrf_exempt
from django.db.models import Q
from .forms import RegisterForm
from django.contrib.auth.decorators import login_required
from django.contrib.auth.forms import AuthenticationForm
from .models import Message

def coming_soon(request):
    return render(request, "coming_soon.html")

# INICIO: Maneja el formulario inicial, guarda el username en sesión y en la DB, y redirige al chat

def login_user(request):
    if request.method == "POST":
        form = AuthenticationForm(request, data=request.POST)

        if form.is_valid():
            user = form.get_user()
            print(request)
            print(user)
            login(request, user)
            return redirect("hellochat")
    else:
        form = AuthenticationForm()

    return render(request, "login.html", {"form": form})

def logout_user(request):
    logout(request)
    return redirect("login")
    

def register(request):
    if request.method == "POST":
        form = RegisterForm(request.POST)
        
        if form.is_valid():
            user = form.save()
            return redirect("login")
    else:
        form = RegisterForm()
    
    return render(request, "register.html", {"form":form})

@login_required
def hellochat(request):
    print("Usuario autenticado:", request.user.is_authenticated)
    print("Usuario:", request.user)
    print("Username:", request.user.username)

    username = request.user.username
    return render(request, "chat.html", {"username": username}) 

# BUSCA USUARIOS: Busca usuarios por texto (query) y devuelve resultados al template
def get_recent_chats(user):
    from .models import Message

    # Trae todos los mensajes donde participa el usuario
    messages = Message.objects.filter(
        Q(sender=user) | Q(receiver=user)
    ).order_by("-timestamp")

    chats = {}
    
    for msg in messages:
        
        if msg.sender_id == user.id:
            other_user = msg.receiver
        else:
            other_user = msg.sender
        
        if other_user.id not in chats:
            chats[other_user.id] = {
                "username": other_user.username,
                "last_message": msg.content,
                "time": msg.timestamp.strftime("%H:%M"),
                "unread": 0
            }
        

    return chats.values()

def search_users(request):
    username = request.user.username    
    query = request.GET.get('query', '')
    users = User.objects.filter(username__icontains=query) if query else []
    recent_chats = list(get_recent_chats(request.user))
    print("💭 CHATS RECIENTES")
    print(recent_chats)
    return render(request, 'chat.html',{'username': username, 'users': users, 'recent_chats': recent_chats, 'query': query})


@csrf_exempt
def upload_audio(request):
    if request.method == "POST":
        audio = request.FILES["audio"]

        path = default_storage.save(f"audios/{audio.name}", audio)

        return JsonResponse({
            "url": f"/media/{path}"
        })

def get_messages(request, user, other_user):

    user = User.objects.get(username=user)
    other_user = User.objects.get(username=other_user)
    
    messages = Message.objects.filter(
        Q(sender=user, receiver=other_user) |
        Q(sender=other_user, receiver=user)
    ).order_by("timestamp")

    data = [
        {
            "sender": msg.sender.username,
            "message": msg.content,
            "timestamp": msg.timestamp.strftime("%H:%M")
        }
        for msg in messages
    ]

    return JsonResponse(data, safe=False)

def user_profile(request, username):
    user_obj = get_object_or_404(User, username=username)
    return render(request, 'user_profile.html', {'user_obj': user_obj})