from django.http import JsonResponse
from django.shortcuts import render, redirect, get_object_or_404
from django.views.decorators.http import (
    require_http_methods,
    require_safe,
    require_POST,
)
from django.contrib.auth.decorators import login_required

from accounts.models import Category
from .models import Book, Thread, Comment
from .forms import ThreadForm, CommentForm
from .utils import (
    generate_image_with_openai,
)


# Index 페이지
def index(request):
    categories = Category.objects.all()
    category_name = request.GET.get('category', '')
    if category_name:
        books = Book.objects.filter(category__name=category_name)
    else:
        books = Book.objects.all()
    context = {
        'categories': categories,
        'books': books,
    }
    return render(request, 'books/index.html', context)

# 장르별 필터링
def filter_category(request):
    category_name = request.GET.get('category', '')
    if category_name:
        books_qs = Book.objects.filter(category__name=category_name)
    else:
        books_qs = Book.objects.all()

    books_list = []
    for b in books_qs:
        desc = b.description or ''
        if len(desc) > 180:
            desc = desc[:180] + '...'
        books_list.append({
            'id': b.pk,
            'title': b.title,
            'description': desc,
            'cover': b.cover,
        })

    return JsonResponse({'books': books_list})

@require_safe
def detail(request, book_pk):
    book = Book.objects.get(pk=book_pk)
    context = {
        "book": book,
    }
    return render(request, "books/detail.html", context)

@login_required
@require_http_methods(["GET", "POST"])
def thread_create(request, book_pk):
    book = Book.objects.get(pk=book_pk)
    if request.method == "POST":
        form = ThreadForm(request.POST, request.FILES)
        if form.is_valid():
            thread = form.save(commit=False)
            thread.book = book
            thread.user = request.user
            thread.save()

            generated_image_path = generate_image_with_openai(thread.title, thread.content, book.title, book.author)
            if generated_image_path:
                thread.cover_img = generated_image_path
                thread.save()
                
            return redirect("books:thread_detail", book.pk, thread.pk)
    else:
        form = ThreadForm()
    context = {
        "form": form,
        "book": book,
    }
    return render(request, "books/thread_create.html", context)


@login_required
@require_safe
def thread_detail(request, book_pk, thread_pk):
    book = Book.objects.get(pk=book_pk)
    thread = Thread.objects.get(pk=thread_pk)
    comment_form = CommentForm()
    context = {
        "book" : book,
        "thread": thread,
        "comment_form" : comment_form,
    }
    return render(request, "books/thread_detail.html", context)



@login_required
@require_http_methods(["GET", "POST"])
def thread_update(request, book_pk, thread_pk):
    book = Book.objects.get(pk=book_pk)
    thread = Thread.objects.get(pk=thread_pk)
    comment_form = CommentForm(request.POST)
    if thread.user == request.user:
        if request.method == "POST":
            form = ThreadForm(request.POST, request.FILES, instance=thread)
            if form.is_valid():
                form.save()  
                return redirect('books:thread_detail', book_pk=book.pk, thread_pk=thread.pk)
        else:
            form = ThreadForm(instance=thread)
    else :
        return redirect('books:index') 
    context = {
        "form": form,
        "book": book,
        "comment_form" : comment_form,
    }
    return render(request, "books/thread_update.html", context)


@login_required
@require_POST
def thread_delete(request, book_pk, thread_pk):
    thread = Thread.objects.get(pk=thread_pk)
    if thread.user == request.user:
        thread.delete()
    return redirect("books:detail", book_pk)


# 쓰레드 좋아요 비동기 처리
@login_required
def likes(request, book_pk, thread_pk):
    thread = Thread.objects.get(pk=thread_pk)
    # filter().exists()를 사용: DB에서 EXISTS 쿼리로 1개 찾으면 멈춤 (빠름, 메모리 효율적)
    # in .all()은 모든 데이터를 메모리에 로드 후 비교해서 느림 (피해야 함)
    if thread.likes.filter(pk=request.user.pk).exists():
        thread.likes.remove(request.user)
        is_liked = False
    else:
        thread.likes.add(request.user)
        is_liked = True
    context = {
        'is_liked': is_liked,
        'likes_count': thread.likes.count(),
    }
    return JsonResponse(context)

# 쓰레드 댓글 비동기 처리
@login_required
@require_POST
def create_comment(request, book_pk, thread_pk):
    thread = get_object_or_404(Thread, pk=thread_pk)
    form = CommentForm(request.POST)
    if form.is_valid():
        comment = form.save(commit=False)
        comment.thread = thread
        comment.user = request.user
        comment.save()
        return JsonResponse({
            'pk': comment.pk,
            'content': comment.content,
            'username': comment.user.username,
            'created_at': comment.created_at.strftime('%Y-%m-%d %H:%M:%S'),
        })
    return redirect('books:thread_detail', book_pk=book_pk, thread_pk=thread_pk)


@login_required
@require_POST
def delete_comment(request, book_pk, comment_pk):
    comment = get_object_or_404(Comment, pk=comment_pk)
    thread_pk = comment.thread.pk
    if comment.user == request.user:
        comment.delete()
        return JsonResponse({'deleted': True, 'comment_pk': comment_pk})
    return redirect('books:thread_detail', book_pk=book_pk, thread_pk=thread_pk)