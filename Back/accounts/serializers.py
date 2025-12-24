from rest_framework import serializers
from django.contrib.auth import get_user_model
from dj_rest_auth.registration.serializers import RegisterSerializer
from books.serializers import BookSimpleSerializer

from threads.serializers import ThreadSimpleSerializer, CommentSerializer
from badges.serializers import UserBadgeSerializer

User = get_user_model()
from .models import Notification

class CustomRegisterSerializer(RegisterSerializer):
    email = serializers.EmailField(required=True)

    def __init__(self, *args, **kwargs):
        print("Using CustomRegisterSerializer")
        super().__init__(*args, **kwargs)

    def save(self, request):
        user = super().save(request)
        return user

class NotificationSerializer(serializers.ModelSerializer):
    class Meta:
        model = Notification
        fields = ('id', 'type', 'payload', 'is_read', 'created_at')

class UserSerializer(serializers.ModelSerializer):
    followers_count = serializers.IntegerField(source='followers.count', read_only=True)
    followings_count = serializers.IntegerField(source='followings.count', read_only=True)
    is_following = serializers.SerializerMethodField()

    liked_books = BookSimpleSerializer(many=True, read_only=True)
    threads = ThreadSimpleSerializer(many=True, read_only=True)
    
    # 역참조 필드들은 조회 전용으로 설정
    comments = serializers.PrimaryKeyRelatedField(many=True, read_only=True)
    liked_threads = serializers.PrimaryKeyRelatedField(many=True, read_only=True)
    user_badges = UserBadgeSerializer(many=True, read_only=True)
    notifications = NotificationSerializer(many=True, read_only=True)

    class Meta:
        model = User
        fields = ('id', 'username', 'email', 'password', 'followers_count', 'followings_count', 'is_following', 'threads', 'comments', 'liked_books', 'liked_threads', 'reputation', 'rank', 'user_badges', 'notifications')
        extra_kwargs = {
            'password': {'write_only': True},
            'username': {'required': False},
            'email': {'required': True},
            # 클라이언트가 임의로 아래의 필드들을 수정할 수 없도록 해야함.
            'reputation': {'read_only': True},
            'rank': {'read_only': True},
        }
    
    def create(self, validated_data):
        user = User.objects.create_user(**validated_data)
        return user

    def get_is_following(self, obj):
        request = self.context.get('request')
        if request and request.user.is_authenticated:
            return obj.followers.filter(pk=request.user.pk).exists()
        return False
