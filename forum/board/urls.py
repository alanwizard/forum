from django.urls import path
from . import views

urlpatterns = [
    path('', views.index, name='index'),
    path('register/', views.register_view, name='register'),
    path('login/', views.login_view, name='login'),
    path('logout/', views.logout_view, name='logout'),
    path('topics/create/', views.create_topic, name='create_topic'),
    path('topics/<int:topic_id>/comments/', views.get_comments, name='get_comments'),
    path('topics/<int:topic_id>/comments/add/', views.add_comment, name='add_comment'),
    path('topics/<int:topic_id>/delete/', views.delete_topic, name='delete_topic'),
    path('topics/<int:topic_id>/edit/', views.edit_topic, name='edit_topic'),
    path('comments/<int:comment_id>/delete/', views.delete_comment, name='delete_comment'),
    path('comments/<int:comment_id>/edit/', views.edit_comment, name='edit_comment'),
    path('profile/', views.profile_view, name='profile'),

    # API endpoints
    path('api/topics/', views.TopicListAPI.as_view(), name='api_topics'),
    path('api/topics/<int:pk>/', views.TopicDetailAPI.as_view(), name='api_topic_detail'),
    path('api/topics/<int:topic_id>/comments/', views.CommentListAPI.as_view(), name='api_comments'),
    path('api/me/', views.UserProfileAPI.as_view(), name='api_me'),
]