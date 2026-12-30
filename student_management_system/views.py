from django.shortcuts import render,redirect,HttpResponse
from app.EmailBackEnd import EmailBackEnd
from django.contrib.auth import authenticate,logout,login 
from django.contrib import messages 
from django.contrib.auth.decorators import login_required 
from app.models import CustomUser

GUEST_EMAIL = 'guest@erp.com'
GUEST_PASSWORD = 'guest123'
GUEST_USER_TYPE = '1'


def ensure_guest_user():
    if CustomUser.objects.filter(email=GUEST_EMAIL).exists():
        return
    username = 'guest'
    counter = 1
    while CustomUser.objects.filter(username=username).exists():
        username = f'guest_{counter}'
        counter += 1
    CustomUser.objects.create_user(
        username=username,
        email=GUEST_EMAIL,
        password=GUEST_PASSWORD,
        first_name='Guest',
        last_name='User',
        user_type=GUEST_USER_TYPE,
        is_staff=False,
        is_superuser=False,
    )


def BASE(request):
    return render(request, 'base.html')

def LOGIN(request):
    return render(request, 'login.html') 

def doLogin(request):
    if request.method != "POST":
        return redirect('login')
    email = request.POST.get('email')
    password = request.POST.get('password')
    if email == GUEST_EMAIL and password == GUEST_PASSWORD:
        ensure_guest_user()
    user = EmailBackEnd.authenticate(request,username=email,
                                            password=password,)
    if user!=None:
        login(request,user)
        user_type = user.user_type
        if user_type == '1':
            return redirect('hod_home')
        elif user_type == '2':
            return redirect('staff_home')
        elif user_type == '3':
            return redirect('student_home')
        else:
            messages.error(request,'Email and Password Are Invalid !')
            return redirect('login')     
    else:
        messages.error(request,'Email and Password Are Invalid !')
        return redirect('login')                                               

def doLogout(request):
    logout(request)
    return redirect('login') 

@login_required(login_url='/')       

def PROFILE(request):
    user = CustomUser.objects.get(id = request.user.id)
    
    context = {
        "user":user,
    }
    return render(request,'profile.html',context) 

@login_required(login_url='/')
def PROFILE_UPDATE(request):
    if request.method == "POST":
        profile_pic = request.FILES.get('profile_pic')
        first_name = request.POST.get('first_name')
        last_name = request.POST.get('last_name')
        #email = request.POST.get('email')
        #username = request.POST.get('username')
        password = request.POST.get('password')
        print(profile_pic)
        
        try:
            customuser = CustomUser.objects.get(id = request.user.id)
            customuser.first_name = first_name
            customuser.last_name = last_name
            
            if password !=None and password != "":
                if customuser.email == GUEST_EMAIL:
                    messages.warning(request, 'Password cannot be changed for the guest account.')
                else:
                    customuser.set_password(password)
            if profile_pic !=None and profile_pic != "":
                customuser.profile_pic = profile_pic
            customuser.save()
            messages.success(request,'Your Profile Updated Successfully !')
            return redirect('profile')    
        except:
            messages.error(request,'Failed To Update Your Profile !')
    return render(request,'profile.html')    