from rest_framework import serializers
from .models import Category, Book, Thread, Comment

# Category 관련 serializer -----------------------------------
# 전체 카테고리 목록을 반환할 때 사용
class CategoryListSerializer(serializers.ModelSerializer):
    class Meta:
        model = Category
        fields = ("id", "name",)


# Book 관련 serializer -------------------------------------
# 도서 목록용 (간단한 정보만)
class BookListSerializer(serializers.ModelSerializer):
    class Meta:
        model = Book
        fields = ("id", "title", "author", "isbn", "cover",)


# 단일 도서 상세용 serializer
# - category(nested)
# - 해당 도서에 연결된 threads 목록(nested)
# - 해당 도서에 연결된 threads 개수 (annotate로 제공)
class BookSerializer(serializers.ModelSerializer):

    # 카테고리 nested serializer
    category = CategoryListSerializer(many=False, read_only=True)

    # 쓰레드 항목 nested serializer (id, title, content, reading_date)
    class ThreadDetailSerializer(serializers.ModelSerializer):
        class Meta:
            model = Thread
            fields = ("id", "title", "content", "reading_date",)

    # 역참조 related_name='threads'를 사용하여 가져옴
    threads = ThreadDetailSerializer(many=True, read_only=True)

    # 쓰레드 개수를 반환하기 위한 필드
    num_of_threads = serializers.SerializerMethodField()

    class Meta:
        model = Book
        fields = (
            "id",
            "category",
            "threads",
            "num_of_threads",
            "title",
            "description",
            "isbn",
            "cover",
            "publisher",
            "pub_date",
            "author",
            "customer_review_rank",
        )

    def get_num_of_threads(self, obj):
        return obj.num_of_threads


# Thread 관련 serializer -----------------------------------
# 쓰레드 목록용 (각 쓰레드와 연결된 도서의 title 포함)
class ThreadListSerializer(serializers.ModelSerializer):

    class BookTitleSerializer(serializers.ModelSerializer):
        class Meta:
            model = Book
            fields = ("title",)

    book = BookTitleSerializer(many=False, read_only=True)

    class Meta:
        model = Thread
        fields = ("id", "title", "book",)


# 쓰레드 상세용 serializer
# - 연결된 댓글(comments) 목록(nested)
# - 댓글 개수(num_of_comments)
class ThreadSerializer(serializers.ModelSerializer):

    # 연결된 도서의 title만 보여주는 nested serializer
    class BookTitleSerializer(serializers.ModelSerializer):
        class Meta:
            model = Book
            fields = ("title",)

    book = BookTitleSerializer(many=False, read_only=True)

    # 댓글 nested serializer
    class CommentDetailSerializer(serializers.ModelSerializer):
        # 댓글 안에 포함될 thread의 title만 serializing.
        class ThreadTitleSerializer(serializers.ModelSerializer):
            class Meta:
                model = Thread
                fields = ("title",)

        thread = ThreadTitleSerializer(many=False, read_only=True)

        class Meta:
            model = Comment
            fields = (
                "id",
                "thread",
                "content",
                "created_at",
                "updated_at",
            )

    # 역참조 related_name='comments'를 사용
    comments = CommentDetailSerializer(many=True, read_only=True)

    # annotate로 채워지는 댓글 개수
    num_of_comments = serializers.SerializerMethodField()

    class Meta:
        model = Thread
        fields = (
            "id",
            "book",
            "comments",
            "num_of_comments",
            "title",
            "content",
            "reading_date",
            "created_at",
            "updated_at",
        )

    # views에서 annotate로 채운 num_of_comments 값을 반환
    def get_num_of_comments(self, obj):
        return obj.num_of_comments


# Comment 관련 serializer -----------------------------------
# 댓글 상세/응답용 serializer (thread의 title 포함)
class CommentSerializer(serializers.ModelSerializer):
    
    class ThreadTitleSerializer(serializers.ModelSerializer):
        class Meta:
            model = Thread
            fields = ('title',)
    
    # 읽기 전용으로 thread의 title을 포함
    thread = ThreadTitleSerializer(many=False, read_only=True)

    class Meta:
        model = Comment
        fields = ('id', 'thread', 'content', 'created_at', 'updated_at',)


# 생성용 serializer들 ---------------------------------------
# Thread 생성용: 입력 필드(title, content, reading_date)를 허용
# view에서 전달하여 설정하므로 읽기 전용으로 둠
class ThreadCreateSerializer(serializers.ModelSerializer):
    
    class BookTitleSerializer(serializers.ModelSerializer):
        class Meta:
            model = Book
            fields = ('title',)
    
    book = BookTitleSerializer(read_only=True)
    
    class Meta:
        model = Thread
        fields = ('id', 'book', 'title', 'content', 'reading_date', 'created_at', 'updated_at',)
        read_only_fields = ('id', 'book', 'created_at', 'updated_at',)


# Comment 생성용: content를 입력받고, thread는 view에서 전달하여 설정하므로 읽기 전용으로 둠
class CommentCreateSerializer(serializers.ModelSerializer):

    class ThreadTitleSerializer(serializers.ModelSerializer):
        class Meta:
            model = Thread
            fields = ('title',)

    thread = ThreadTitleSerializer(read_only=True)

    class Meta:
        model = Comment
        fields = ('id', 'thread', 'content', 'created_at', 'updated_at',)
        read_only_fields = ('id', 'thread', 'created_at', 'updated_at',)
