from rest_framework.decorators import api_view, permission_classes
from rest_framework.permissions import IsAuthenticated, IsAuthenticatedOrReadOnly, AllowAny
from rest_framework.response import Response
from rest_framework import status
from django.shortcuts import get_object_or_404
from django.db.models import Count
from .models import Thread, Comment
from .serializers import (
    ThreadListSerializer, 
    ThreadDetailSerializer, 
    CommentSerializer,
    ThreadSimpleSerializer
)

@api_view(['GET', 'POST'])
@permission_classes([IsAuthenticatedOrReadOnly])
def thread_list_create(request):
    if request.method == 'GET':
        threads = Thread.objects.all().order_by('-created_at')
        serializer = ThreadListSerializer(threads, many=True, context={'request': request})
        return Response(serializer.data)
    elif request.method == 'POST':
        serializer = ThreadDetailSerializer(data=request.data, context={'request': request})
        if serializer.is_valid():
            serializer.save(user=request.user)
            return Response(serializer.data, status=status.HTTP_201_CREATED)
        return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)

@api_view(['GET', 'PUT', 'DELETE'])
@permission_classes([IsAuthenticatedOrReadOnly])
def thread_detail(request, thread_pk):
    thread = get_object_or_404(Thread, pk=thread_pk)
    
    if request.method == 'GET':
        serializer = ThreadDetailSerializer(thread, context={'request': request})
        return Response(serializer.data)
    
    # Check permission for PUT/DELETE
    if thread.user != request.user:
        return Response({'detail': 'No permission'}, status=status.HTTP_403_FORBIDDEN)

    if request.method == 'PUT':
        serializer = ThreadDetailSerializer(thread, data=request.data, partial=True)
        if serializer.is_valid():
            serializer.save()
            return Response(serializer.data)
        return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)
        
    elif request.method == 'DELETE':
        thread.delete()
        return Response(status=status.HTTP_204_NO_CONTENT)

@api_view(['POST'])
@permission_classes([IsAuthenticated])
def thread_likes(request, thread_pk):
    thread = get_object_or_404(Thread, pk=thread_pk)
    if thread.like_users.filter(pk=request.user.pk).exists():
        thread.like_users.remove(request.user)
        liked = False
    else:
        thread.like_users.add(request.user)
        liked = True
    return Response({'liked': liked, 'count': thread.like_users.count()})

@api_view(['GET', 'POST'])
@permission_classes([IsAuthenticatedOrReadOnly])
def comment_list_create(request, thread_pk):
    thread = get_object_or_404(Thread, pk=thread_pk)
    if request.method == 'GET':
        comments = thread.comments.all()
        serializer = CommentSerializer(comments, many=True)
        return Response(serializer.data)
    
    elif request.method == 'POST':
        # Decorator handles authentication check
        serializer = CommentSerializer(data=request.data)
        if serializer.is_valid():
            serializer.save(thread=thread, user=request.user)
            return Response(serializer.data, status=status.HTTP_201_CREATED)
        return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)

@api_view(['DELETE'])
@permission_classes([IsAuthenticated])
def comment_delete(request, comment_pk):
    comment = get_object_or_404(Comment, pk=comment_pk)
    if comment.user != request.user:
         return Response({'detail': 'No permission'}, status=status.HTTP_403_FORBIDDEN)
    comment.delete()
    return Response(status=status.HTTP_204_NO_CONTENT)

@api_view(['GET'])
@permission_classes([AllowAny])
def top_threads(request):
    threads = Thread.objects.annotate(like_count=Count('like_users')).order_by('-like_count', '-created_at')[:5]
    serializer = ThreadListSerializer(threads, many=True, context={'request': request})
    return Response(serializer.data)

@api_view(['GET'])
@permission_classes([IsAuthenticated])
def my_threads(request):
    threads = Thread.objects.filter(user=request.user) \
                            .only('id', 'title', 'created_at') \
                            .order_by('-created_at')
    serializer = ThreadSimpleSerializer(threads, many=True)
    return Response(serializer.data)

@api_view(["GET"])
@permission_classes([IsAuthenticated])
def following_threads(request):
    # 1. 내가 팔로우하는 유저들 조회
    following_users = request.user.followings.all()
    
    # 2. 그 유저들이 쓴 글만 필터링 (최신순)
    threads = Thread.objects.filter(
        user__in=following_users
    ).order_by("-created_at")
    
    # 3. 목록용 시리얼라이저 사용
    serializer = ThreadListSerializer(threads, many=True, context={'request': request})
    return Response(serializer.data)
