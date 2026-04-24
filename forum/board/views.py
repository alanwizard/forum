import json
from django.shortcuts import render
from django.http import JsonResponse
from django.contrib.auth import authenticate, login as auth_login, logout as auth_logout
from django.contrib.auth.models import User
from django.contrib.auth.decorators import login_required
from .models import Topic, Comment, Profile
from .forms import TopicForm, CommentForm, RegisterForm

def index(request):
    topics = Topic.objects.all().order_by('-date')
    return render(request, 'board/index.html', {'topics': topics})

def register_view(request):
    if request.method == 'POST':
        data = json.loads(request.body)
        username = data.get('username', '').strip()
        email = data.get('email', '').strip()
        password = data.get('password', '')
        password2 = data.get('password2', '')

        if not username or not email or not password or not password2:
            return JsonResponse({'success': False, 'error': 'Заполните все поля'})
        if password != password2:
            return JsonResponse({'success': False, 'error': 'Пароли не совпадают'})
        if User.objects.filter(username=username).exists():
            return JsonResponse({'success': False, 'error': 'Имя пользователя уже занято'})
        if User.objects.filter(email=email).exists():
            return JsonResponse({'success': False, 'error': 'Email уже используется'})

        user = User.objects.create_user(username=username, email=email, password=password)
        Profile.objects.create(user=user, avatar=username[0].upper())
        return JsonResponse({'success': True})

    return JsonResponse({'success': False, 'error': 'Неверный метод'})
def login_view(request):
    if request.method == 'POST':
        data = json.loads(request.body)
        username = data.get('username')
        password = data.get('password')

        user = authenticate(request, username=username, password=password)
        if user:
            auth_login(request, user)
            return JsonResponse({'success': True, 'user': {'username': user.username}})
        return JsonResponse({'success': False, 'error': 'Неверное имя или пароль'})

    return JsonResponse({'success': False, 'error': 'Неверный метод'})

def logout_view(request):
    if request.method == 'POST':
        auth_logout(request)
        return JsonResponse({'success': True})
    return JsonResponse({'success': False})

@login_required
def create_topic(request):
    if request.method == 'POST':
        data = json.loads(request.body)
        form = TopicForm(data)
        if form.is_valid():
            topic = form.save(commit=False)
            topic.author = request.user
            topic.save()
            return JsonResponse({'success': True, 'id': topic.id})
        else:
            errors = list(form.errors.values())[0][0]
            return JsonResponse({'success': False, 'error': errors})

    return JsonResponse({'success': False, 'error': 'Ошибка'})

@login_required
def edit_topic(request, topic_id):
    if request.method == 'POST':
        data = json.loads(request.body)
        topic = Topic.objects.get(id=topic_id)
        if topic.author == request.user:
            form = TopicForm(data, instance=topic)
            if form.is_valid():
                form.save()
                return JsonResponse({'success': True})
            else:
                errors = list(form.errors.values())[0][0]
                return JsonResponse({'success': False, 'error': errors})
    return JsonResponse({'success': False, 'error': 'Ошибка'})

@login_required
def delete_topic(request, topic_id):
    if request.method == 'POST':
        topic = Topic.objects.get(id=topic_id)
        if topic.author == request.user:
            topic.delete()
            return JsonResponse({'success': True})
    return JsonResponse({'success': False, 'error': 'Ошибка'})

def get_comments(request, topic_id):
    comments = Comment.objects.filter(topic_id=topic_id).order_by('date')
    data = [{
        'id': c.id,
        'text': c.text,
        'author': c.author.username,
        'date': c.date.strftime('%d.%m.%Y %H:%M')
    } for c in comments]
    return JsonResponse({'comments': data})

@login_required
def add_comment(request, topic_id):
    if request.method == 'POST':
        data = json.loads(request.body)
        form = CommentForm(data)
        if form.is_valid():
            comment = form.save(commit=False)
            comment.topic_id = topic_id
            comment.author = request.user
            comment.save()
            return JsonResponse({'success': True})
        else:
            errors = list(form.errors.values())[0][0]
            return JsonResponse({'success': False, 'error': errors})
    return JsonResponse({'success': False, 'error': 'Ошибка'})

@login_required
def delete_comment(request, comment_id):
    if request.method == 'POST':
        comment = Comment.objects.get(id=comment_id)
        if comment.author == request.user:
            comment.delete()
            return JsonResponse({'success': True})
    return JsonResponse({'success': False, 'error': 'Ошибка'})

@login_required
def edit_comment(request, comment_id):
    if request.method == 'POST':
        data = json.loads(request.body)
        comment = Comment.objects.get(id=comment_id)
        if comment.author == request.user:
            form = CommentForm(data, instance=comment)
            if form.is_valid():
                form.save()
                return JsonResponse({'success': True})
            else:
                errors = list(form.errors.values())[0][0]
                return JsonResponse({'success': False, 'error': errors})
    return JsonResponse({'success': False, 'error': 'Ошибка'})
@login_required
def profile_view(request):
    topics = Topic.objects.filter(author=request.user).order_by('-date')
    comments = Comment.objects.filter(author=request.user).order_by('-date')
    return render(request, 'board/profile.html', {
        'topics': topics,
        'comments': comments,
        'topics_count': topics.count(),
        'comments_count': comments.count(),
    })
from rest_framework import generics, permissions
from rest_framework.response import Response
from rest_framework.views import APIView
from .serializers import TopicSerializer, CommentSerializer, UserSerializer

class TopicListAPI(generics.ListCreateAPIView):
    queryset = Topic.objects.all().order_by('-date')
    serializer_class = TopicSerializer
    permission_classes = [permissions.IsAuthenticatedOrReadOnly]

    def perform_create(self, serializer):
        serializer.save(author=self.request.user)

class TopicDetailAPI(generics.RetrieveUpdateDestroyAPIView):
    queryset = Topic.objects.all()
    serializer_class = TopicSerializer
    permission_classes = [permissions.IsAuthenticatedOrReadOnly]

class CommentListAPI(generics.ListCreateAPIView):
    serializer_class = CommentSerializer
    permission_classes = [permissions.IsAuthenticatedOrReadOnly]

    def get_queryset(self):
        return Comment.objects.filter(topic_id=self.kwargs['topic_id']).order_by('date')

    def perform_create(self, serializer):
        serializer.save(author=self.request.user, topic_id=self.kwargs['topic_id'])

class UserProfileAPI(APIView):
    permission_classes = [permissions.IsAuthenticated]

    def get(self, request):
        serializer = UserSerializer(request.user)
        return Response(serializer.data)