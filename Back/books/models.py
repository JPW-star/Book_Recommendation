from django.db import models
from django.core.validators import MinValueValidator, MaxValueValidator

# Create your models here.
class Category(models.Model):
    '''
    도서의 카테고리 클래스
    -> 예시 데이터(공포/스릴러, 로맨스 등)
    '''
    name = models.CharField(max_length=15)

class Book(models.Model):
    '''
    도서 클래스
    - 도서의 속성들을 필드로 가진다.
    - Category 클래스와 N(Book):1(Category)의 관계를 맺고 있음
    '''
    # Category 클래스와 N:1 관계 형성 필드
    # 데이터 무결성을 위해 CASCADE 설정.
    # -> Category 인스턴스 삭제 시, 이 인스턴스와 연결된 Book 인스턴스들도 같이 삭제.
    category = models.ForeignKey(Category, on_delete=models.CASCADE, related_name='books')
    # 제목
    title = models.CharField(max_length=30)
    # 설명
    description = models.TextField()
    # 도서의 고유 넘버: 10자리 또는 13자리 숫자들로 구성
    # max_length = 13으로 설정했으나, fixtures 데이터 형식에 따르기 위해, max limit를 삭제함.
    isbn = models.IntegerField()
    # 커버 이미지
    cover = models.ImageField()
    # 출판사
    publisher = models.CharField(max_length=20)
    # 출간일
    pub_date = models.DateField()
    # 저자명
    author = models.CharField(max_length=30)
    # 회원 리뷰 평점
    # 0 ~ 10 사이의 정수로 제한. 이를 어길 시, ValidationError 발생
    customer_review_rank = models.IntegerField(
        validators=[MinValueValidator(0), MaxValueValidator(10)],
    )
    
class Thread(models.Model):
    '''
    유저 작성 게시글 클래스
    - 해당 앱에서는 게시글을 Thread로 지칭한다.
    - 유저는 Thread를 통해, 자신의 도서에 대한 감상/평가 등을 공유할 수 있다.
    - 일반적인 게시글 + '독서일' 필드를 가진다.
    - Book 클래스와 N(Thread):1(Book)의 관계를 맺고 있음
      -> 게시글이 작성된 대상 도서 관계를 나타낸다.
    '''
    # Book 클래스와 N:1 관계 형성 필드
    # 데이터 무결성을 위해 CASCADE 설정.
    # -> Book 인스턴스 삭제 시, 이 인스턴스와 연결된 Thread 인스턴스들도 같이 삭제.
    book = models.ForeignKey(Book, on_delete=models.CASCADE, related_name='threads')
    # 제목
    title = models.CharField(max_length=30)
    # 내용
    content = models.TextField()
    # 쓰레드 등록 시, 사용되는 읽은 날짜(연도-월-일)
    reading_date = models.DateField()
    # 데이터 생성 시각
    created_at = models.DateTimeField(auto_now_add=True)
    # 데이터 수정 시각
    updated_at = models.DateTimeField(auto_now=True)
    
class Comment(models.Model):
    '''
    쓰레드(게시글)에 달 수 있는 댓글 클래스
    Thread 클래스와 N(Comment):1(Thread)의 관계를 맺고 있음
    '''
    # Thread 클래스와 N:1 관계 형성 필드
    # 데이터 무결성을 위해 CASCADE 설정.
    # -> Thread 인스턴스 삭제 시, 이 인스턴스와 연결된 Comment 인스턴스들도 같이 삭제.
    thread = models.ForeignKey(Thread, on_delete=models.CASCADE, related_name='comments')
    # 댓글 내용
    content = models.TextField()
    # 데이터 생성 시각
    created_at = models.DateTimeField(auto_now_add=True)
    # 데이터 수정 시각
    updated_at = models.DateTimeField(auto_now=True)