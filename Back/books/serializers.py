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

class BookDetailSerializer(serializers.ModelSerializer):
    category = CategorySerializer(read_only=True)
    threads = serializers.PrimaryKeyRelatedField(many=True, read_only=True)
    class Meta:
        model = Book
        fields = '__all__'
