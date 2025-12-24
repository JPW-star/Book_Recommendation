from rest_framework import serializers
from django.contrib.auth import get_user_model
from dj_rest_auth.registration.serializers import RegisterSerializer
from books.serializers import BookSimpleSerializer

from threads.serializers import ThreadSimpleSerializer

User = get_user_model()

class CustomRegisterSerializer(RegisterSerializer):
    email = serializers.EmailField(required=False)

    def __init__(self, *args, **kwargs):
        print("Using CustomRegisterSerializer")
        super().__init__(*args, **kwargs)

    def save(self, request):
        user = super().save(request)
        return user

class UserSerializer(serializers.ModelSerializer):
    followers_count = serializers.IntegerField(source='followers.count', read_only=True)
    followings_count = serializers.IntegerField(source='followings.count', read_only=True)
    is_following = serializers.SerializerMethodField()

    liked_books = BookSimpleSerializer(many=True, read_only=True)
    threads = ThreadSimpleSerializer(many=True, read_only=True)

    class Meta:
        model = User
        fields = ('id', 'username', 'email', 'password', 'followers_count', 'followings_count', 'is_following', 'threads', 'comments', 'liked_books', 'liked_threads', 'reputation', 'rank')
        extra_kwargs = {
            'password': {'write_only': True},
            'username': {'required': False},
            'email': {'required': False},
        }
    
    def create(self, validated_data):
        user = User.objects.create_user(**validated_data)
        return user

    def get_is_following(self, obj):
        request = self.context.get('request')
        if request and request.user.is_authenticated:
            return obj.followers.filter(pk=request.user.pk).exists()
        return False
