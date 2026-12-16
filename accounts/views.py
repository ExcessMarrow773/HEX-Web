from django.http import HttpResponseRedirect, JsonResponse
from django.shortcuts import render, get_object_or_404
from django.contrib.auth.views import LoginView, LogoutView
from django.contrib.auth.decorators import login_required
from django.contrib.auth import get_user_model, login
from django.shortcuts import redirect
from django.views.decorators.http import require_POST
from django.views.decorators.csrf import csrf_exempt

from accounts.forms import ProfilePasswordChange, ProfileUsernameChange, CustomAuthenticationForm, CustomUserCreationForm

from accounts.models import Profile
from posts.models import Post

from itertools import chain
from operator import attrgetter
import os
import json

User = get_user_model()

# Create your views here.


@login_required()
def settings(request):
	userModel = get_object_or_404(User, username=request.user.username)

	if request.method == "POST":
		if 'changeUsername/' in request.path:
			form = ProfileUsernameChange(request.POST, instance=userModel)
		elif 'changePassword/' in request.path:
			form = ProfilePasswordChange(user=request.user, data=request.POST)
		
		if form.is_valid():
			form.save()
			return redirect('accounts:settings')
	else:
		if 'changeUsername/' in request.path:
			form = ProfileUsernameChange(instance=userModel)
		elif 'changePassword/' in request.path:
			form = ProfilePasswordChange(user=request.user)

	context = {'form': form, 'mymodel_instance': userModel}

	return render(request, 'accounts/settings.html', context)

@csrf_exempt
def register(request):
	if request.method == 'POST':
		form = CustomUserCreationForm(request.POST)
		if form.is_valid():
			user = form.save()
			login(request, user)
			return redirect('app:index')
	else:
		form = CustomUserCreationForm()
	return render(request, 'register.html', {'form':form})

def profile(request, pk):
	user_account = get_object_or_404(User, pk=pk)
	user_profile = user_account.profile
	user_posts = Post.objects.all().filter(author=user_profile)

	context = {
		'profile': user_profile,
		'account': user_account.name,
		'account_posts': user_posts
	}
	return render(request, 'accounts/profile.html', context)

class CustomLoginView(LoginView):
	template_name = 'accounts/login.html'
	authentication_form = CustomAuthenticationForm

class CustomLogoutView(LogoutView):
	template_name = 'accounts/index.html'