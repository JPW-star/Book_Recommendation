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

class ThreadSimpleSerializer(serializers.ModelSerializer):
    class Meta:
        model = Thread
        fields = ('id', 'title', 'created_at', 'book')

class ThreadListSerializer(serializers.ModelSerializer):
    user = UserSimpleSerializer(read_only=True)
    like_count = serializers.IntegerField(source='like_users.count', read_only=True)
    comment_count = serializers.IntegerField(source='comments.count', read_only=True)
    is_liked = serializers.SerializerMethodField()
    
    class Meta:
        model = Thread
        fields = ('id', 'content', 'title', 'user', 'book', 'created_at', 'like_count', 'comment_count', 'is_liked')

    def get_is_liked(self, obj):
        user = self.context.get('request').user
        if user.is_authenticated:
            return obj.like_users.filter(pk=user.pk).exists()
        return False

    def to_representation(self, instance):
        response = super().to_representation(instance)
        response['book'] = BookSimpleSerializer(instance.book).data
        return response

class ThreadDetailSerializer(serializers.ModelSerializer):
    user = UserSimpleSerializer(read_only=True)
    comments = CommentSerializer(many=True, read_only=True)
    like_count = serializers.IntegerField(source='like_users.count', read_only=True)
    comment_count = serializers.IntegerField(source='comments.count', read_only=True)
    is_liked = serializers.SerializerMethodField()

    class Meta:
        model = Thread
        fields = '__all__'
        read_only_fields = ('like_users', 'user')

    def get_is_liked(self, obj):
        user = self.context.get('request').user
        if user.is_authenticated:
            return obj.like_users.filter(pk=user.pk).exists()
        return False

    def to_representation(self, instance):
        response = super().to_representation(instance)
        response['book'] = BookSimpleSerializer(instance.book).data
        return response
