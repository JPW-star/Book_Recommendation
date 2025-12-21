from rest_framework import serializers
from .models import Thread, Comment
from django.contrib.auth import get_user_model
from books.serializers import BookSimpleSerializer

User = get_user_model()

class UserSimpleSerializer(serializers.ModelSerializer):
    class Meta:
        model = User
        fields = ('id', 'username')

class CommentSerializer(serializers.ModelSerializer):
    user = UserSimpleSerializer(read_only=True)
    class Meta:
        model = Comment
        fields = '__all__'
        read_only_fields = ('thread', 'user')

class ThreadListSerializer(serializers.ModelSerializer):
    user = UserSimpleSerializer(read_only=True)
    book = BookSimpleSerializer(read_only=True)
    like_count = serializers.IntegerField(source='like_users.count', read_only=True)
    
    class Meta:
        model = Thread
        fields = ('id', 'title', 'user', 'book', 'created_at', 'like_count')

class ThreadDetailSerializer(serializers.ModelSerializer):
    user = UserSimpleSerializer(read_only=True)
    book = BookSimpleSerializer(read_only=True)
    comments = CommentSerializer(many=True, read_only=True)
    like_count = serializers.IntegerField(source='like_users.count', read_only=True)

    class Meta:
        model = Thread
        fields = '__all__'
        read_only_fields = ('like_users', 'user')
