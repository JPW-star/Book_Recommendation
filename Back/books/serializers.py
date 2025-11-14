from rest_framework import serializers
from .models import Category, Book, Thread

# Category 클래스의 serializer 작성

# For : 전체 Category 목록
class CategoryListSerializer(serializers.ModelSerializer):
    class Meta:
        model = Category
        fields = ('id', 'name')



# Book 클래스의 serializer 작성

# For : 전체 Book 목록
class BookListSerializer(serializers.ModelSerializer):
    class Meta:
        model = Book
        fields = ('id', 'title', 'author', 'isbn', 'cover')
        
# For: 단일 Book 목록 + 해당 Book 객체와 연결된 [단일 Category(id, name) + 전체 Thread(id, title, content, reading_date)]
class BookSerializer(serializers.ModelSerializer):
        
    category = CategoryListSerializer(many=False, read_only=True)
        
    class ThreadDetailSerializer(serializers.ModelSerializer):
        class Meta:
            model = Thread
            fields = ('id', 'title', 'content', 'reading_date')
    
    threads = ThreadDetailSerializer(many=True, read_only=True)
    
    class Meta:
        model = Book
        fields = '__all__'
   
        

# Thread 클래스의 serializer 작성

# For: 전체 Thread 목록 
class ThreadListSerializer(serializers.ModelSerializer):
    class Meta:
        model = Thread
        fields = ('id', 'title', 'book')
    
    class BookTitleSerializer(serializers.ModelSerializer):
        class Meta:
            model = Book
            fields = ('title',)
    
    book = BookTitleSerializer(many=False, read_only=True)