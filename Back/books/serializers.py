from rest_framework import serializers
from .models import Book, Category

class CategorySerializer(serializers.ModelSerializer):
    books = serializers.PrimaryKeyRelatedField(many=True, read_only=True)
    class Meta:
        model = Category
        fields = '__all__'

class BookListSerializer(serializers.ModelSerializer):
    is_liked = serializers.SerializerMethodField()
    like_count = serializers.IntegerField(source='like_users.count', read_only=True)
    cover = serializers.SerializerMethodField()
    
    class Meta:
        model = Book
        fields = '__all__'

    def get_is_liked(self, obj):
        user = self.context.get('request').user
        if user.is_authenticated:
            return obj.like_users.filter(pk=user.pk).exists()
        return False

    def get_cover(self, obj):
        if obj.cover:
            return obj.cover.replace('coversum', 'cover500')
        return obj.cover

class CategorySimpleSerializer(serializers.ModelSerializer):
    class Meta:
        model = Category
        fields = ('id', 'name')

class BookSimpleSerializer(serializers.ModelSerializer):
    category = CategorySimpleSerializer(read_only=True)
    cover = serializers.SerializerMethodField()

    class Meta:
        model = Book
        fields = ('id', 'title', 'author', 'cover', 'category')

    def get_cover(self, obj):
        if obj.cover:
            return obj.cover.replace('coversum', 'cover500')
        return obj.cover

class BookDetailSerializer(serializers.ModelSerializer):
    category = CategorySerializer(read_only=True)
    threads = serializers.PrimaryKeyRelatedField(many=True, read_only=True)
    like_count = serializers.IntegerField(source='like_users.count', read_only=True)
    is_liked = serializers.SerializerMethodField()
    cover = serializers.SerializerMethodField()

    class Meta:
        model = Book
        fields = '__all__'

    def get_is_liked(self, obj):
        user = self.context.get('request').user
        if user.is_authenticated:
            return obj.like_users.filter(pk=user.pk).exists()
        return False

    def get_cover(self, obj):
        if obj.cover:
            return obj.cover.replace('coversum', 'cover500')
        return obj.cover
