from django.db import models
from django.conf import settings

class Category(models.Model):
    name = models.CharField(max_length=100)

    def __str__(self):
        return self.name

class Book(models.Model):
    title = models.CharField(max_length=200)
    author = models.CharField(max_length=100)
    description = models.TextField()
    isbn13 = models.CharField(max_length=13)
    cover = models.URLField() 
    pubdate = models.DateField()
    publisher = models.CharField(max_length=100)
    customerReviewRank = models.IntegerField(default=0)
    subTitle = models.CharField(max_length=200, blank=True)
    
    category = models.ForeignKey(Category, on_delete=models.CASCADE, related_name='books')
    like_users = models.ManyToManyField(settings.AUTH_USER_MODEL, related_name='liked_books', blank=True)

    def __str__(self):
        return self.title
