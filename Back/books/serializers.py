from rest_framework import serializers
from .models import Book, Category

class CategorySerializer(serializers.ModelSerializer):
    books = serializers.PrimaryKeyRelatedField(many=True, read_only=True)
    class Meta:
        model = Category
        fields = '__all__'

class BookListSerializer(serializers.ModelSerializer):
    class Meta:
        model = Book
        fields = '__all__'

class BookSimpleSerializer(serializers.ModelSerializer):
    class Meta:
        model = Book
        fields = ('id', 'title', 'author', 'cover', 'category')

class BookDetailSerializer(serializers.ModelSerializer):
    category = CategorySerializer(read_only=True)
    threads = serializers.PrimaryKeyRelatedField(many=True, read_only=True)
    class Meta:
        model = Book
        fields = '__all__'
