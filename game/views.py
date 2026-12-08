import os

from django.http import HttpResponse, HttpResponseRedirect
from django.shortcuts import redirect, render
from django.contrib.auth.forms import UserCreationForm, AuthenticationForm
from django.contrib.auth import login, authenticate
from django.core.cache import cache
from django.contrib.auth.models import User
from django.utils import timezone
from .models import ChatMessage, UserProfile
from asgiref.sync import sync_to_async

from seabattle import settings

# Create your views here.
async def index(request):

    if request.user.is_authenticated:

        #User = get_user_model()
        list_users = []
        allUsers = await sync_to_async(list)(User.objects.all())  
        keys = []
        for user in allUsers:
            keys.append(f"online-user-{user.id}")
        onlineKeys = cache.get_many(keys)
        user_id_list = []
        for key in onlineKeys:
            user_id_list.append(key.removeprefix("online-user-"))
        for user in allUsers:
            if str(user.id) in user_id_list:
                list_users.append(user.username) 

        fCommentWithDate = False
        try:
            profile = await sync_to_async(UserProfile.objects.get)(user=request.user)
            if(profile.fCommentWithDate):
                fCommentWithDate = True
        except UserProfile.DoesNotExist:        
            fCommentWithDate = False

        last_20_chatmessages = ''
        list_messages = await sync_to_async(list)(ChatMessage.objects.order_by('-datetime')[:20]) 
        for message in list_messages:
            # Returns the object if found, or None if it doesn't exist
            user = next((item for item in allUsers if item.id == message.user_id), None)

            if fCommentWithDate:
                datetext = message.datetime.strftime("%d.%m-%H:%M")
            else:
                datetext = ""     

            if user:
                last_20_chatmessages += user.username + ": "+datetext+" "+message.message+"\n"
            else:
                last_20_chatmessages += 'any' + ": "+message.message+"\n"            

        context = {
            'online_users': list_users,
            'last_20_chatmessages': last_20_chatmessages   
        }
        return render(request, "game/index.html", context)
    else:
        return redirect('login/')

def signup_view(request):
    if request.method == 'POST':
        form = UserCreationForm(request.POST)
        if form.is_valid():
            user = form.save()       # Сохраняем нового пользователя
            login(request, user)     # Выполняем вход
            return redirect('/')     # Перенаправляем на главную страницу
    else:
        form = UserCreationForm()
    return render(request, 'signup.html', {'form': form})

def login_view(request):
    form = AuthenticationForm(data=request.POST or None)
    if request.method == 'POST':
        if form.is_valid():
            username = form.cleaned_data['username']
            password = form.cleaned_data['password']
            user = authenticate(username=username, password=password) # Проверяем учетные данные
            if user:
                login(request, user)  # Выполняем вход
                return redirect('/')  # Перенаправляем на главную страницу
    return render(request, 'login.html', {'form': form})

def seabattle_1C(request):
    filename="seabattle.erf"
    file_path = os.path.join("", filename)
    if os.path.exists(file_path):
        with open(file_path, 'rb') as fh:
            response = HttpResponse(fh.read(), content_type="application/octet-stream")
            response['Content-Disposition'] = f'attachment; filename="{filename}"'
            return response
    else:
        return redirect('/')    
