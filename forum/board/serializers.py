from rest_framework import serializers
from django.contrib.auth.models import User
from .models import Topic, Comment

class UserSerializer(serializers.ModelSerializer):
    class Meta:
        model = User
        fields = ['id', 'username', 'email']

class TopicSerializer(serializers.ModelSerializer):
    author = UserSerializer(read_only=True)
    comments_count = serializers.SerializerMethodField()

    class Meta:
        model = Topic
        fields = ['id', 'title', 'content', 'author', 'date', 'comments_count']

    def get_comments_count(self, obj):
        return obj.comment_set.count()

class CommentSerializer(serializers.ModelSerializer):
    author = UserSerializer(read_only=True)

    class Meta:
        model = Comment
        fields = ['id', 'text', 'author', 'date', 'topic']