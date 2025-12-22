from rest_framework import serializers
from django.contrib.auth import get_user_model
from dj_rest_auth.registration.serializers import RegisterSerializer
from books.serializers import BookSimpleSerializer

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

    liked_books = BookSimpleSerializer(many=True, read_only=True)

    class Meta:
        model = User
        fields = ('id', 'username', 'email', 'password', 'followers_count', 'followings_count', 'threads', 'comments', 'liked_books', 'liked_threads')
        extra_kwargs = {
            'password': {'write_only': True},
            'username': {'required': False},
            'email': {'required': False},
        }
    
    def create(self, validated_data):
        user = User.objects.create_user(**validated_data)
        return user
