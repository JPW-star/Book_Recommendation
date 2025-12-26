from rest_framework.decorators import api_view, permission_classes
from rest_framework.permissions import IsAuthenticated
from rest_framework.response import Response
from rest_framework import status
from django.shortcuts import get_object_or_404
from django.contrib.auth import get_user_model
from google.oauth2 import id_token
from google.auth.transport import requests
import os

User = get_user_model()

from .serializers import UserSerializer
from allauth.socialaccount.providers.google.views import GoogleOAuth2Adapter
from allauth.socialaccount.providers.oauth2.client import OAuth2Client
from dj_rest_auth.registration.views import SocialLoginView
from rest_framework.authtoken.models import Token

@api_view(['POST'])
@permission_classes([IsAuthenticated])
def follow_toggle(request, user_pk):
    person = get_object_or_404(User, pk=user_pk)
    user = request.user
    if user != person:
        if person.followers.filter(pk=user.pk).exists():
            person.followers.remove(user)
            followed = False
        else:
            person.followers.add(user)
            followed = True
        return Response({'followed': followed})
    return Response({'error': 'Cannot follow yourself'}, status=status.HTTP_400_BAD_REQUEST)

@api_view(['PUT', 'DELETE'])
@permission_classes([IsAuthenticated])
def account_management(request):
    user = request.user
    
    if request.method == 'PUT':
        serializer = UserSerializer(user, data=request.data, partial=True)
        if serializer.is_valid(raise_exception=True):
            serializer.save()
            return Response(serializer.data)
            
    elif request.method == 'DELETE':
        user.delete()
        return Response({'message': 'Account deleted successfully'}, status=status.HTTP_204_NO_CONTENT)

@api_view(['GET'])
def profile(request, username):
    person = get_object_or_404(User, username=username)
    serializer = UserSerializer(person, context={'request': request})
    return Response(serializer.data)

class GoogleLogin(SocialLoginView):
    adapter_class = GoogleOAuth2Adapter
    callback_url = "http://localhost:5173/"
    client_class = OAuth2Client

@api_view(['POST'])
def google_login_code(request):
    """
    Authorization Code Flow를 위한 구글 로그인 엔드포인트
    프론트엔드에서 받은 Authorization Code를 처리
    """
    code = request.data.get('code')
    
    if not code:
        return Response(
            {'error': 'Authorization code is required'}, 
            status=status.HTTP_400_BAD_REQUEST
        )
    
    try:
        import requests as http_requests
        from urllib.parse import urlencode
        
        # 1. Authorization Code를 Access Token으로 교환
        token_url = 'https://oauth2.googleapis.com/token'
        token_data = {
            'code': code,
            'client_id': os.getenv('GOOGLE_CLIENT_ID'),
            'client_secret': os.getenv('GOOGLE_CLIENT_SECRET'),
            'redirect_uri': 'http://localhost:5173',  # 프론트엔드 URL
            'grant_type': 'authorization_code'
        }
        
        token_response = http_requests.post(token_url, data=token_data)
        token_json = token_response.json()
        
        if 'error' in token_json:
            return Response(
                {'error': token_json.get('error_description', 'Token exchange failed')},
                status=status.HTTP_400_BAD_REQUEST
            )
        
        access_token = token_json.get('access_token')
        id_token_str = token_json.get('id_token')
        
        # 2. Access Token을 사용하여 사용자 정보 가져오기 (ID Token local verify 대신 API 사용으로 Clock Skew 해결)
        userinfo_url = 'https://www.googleapis.com/oauth2/v3/userinfo'
        userinfo_response = http_requests.get(
            userinfo_url,
            headers={'Authorization': f'Bearer {access_token}'}
        )
        idinfo = userinfo_response.json()
        
        if 'error' in idinfo:
            return Response(
                {'error': idinfo.get('error_description', 'Failed to get user info')},
                status=status.HTTP_400_BAD_REQUEST
            )
        
        email = idinfo.get('email')
        name = idinfo.get('name', '')
        
        if not email:
            return Response(
                {'error': 'Email not found in Google account'},
                status=status.HTTP_400_BAD_REQUEST
            )
        
        # 3. 사용자 생성 또는 조회
        user, created = User.objects.get_or_create(
            email=email,
            defaults={
                'username': email.split('@')[0],
            }
        )
        
        # 4. 토큰 생성
        token, _ = Token.objects.get_or_create(user=user)
        
        return Response({
            'key': token.key,
            'user': {
                'id': user.id,
                'username': user.username,
                'email': user.email,
            }
        })
        
    except Exception as e:
        print(f"Google login error: {str(e)}")
        return Response(
            {'error': str(e)},
            status=status.HTTP_500_INTERNAL_SERVER_ERROR
        )
from .models import Notification

@api_view(['POST'])
@permission_classes([IsAuthenticated])
def notification_read(request, notification_pk):
    notification = get_object_or_404(Notification, pk=notification_pk)
    if notification.user != request.user:
        return Response({'error': 'You do not have permission to access this notification.'}, status=status.HTTP_403_FORBIDDEN)
    
    notification.is_read = True
    notification.save()
    return Response({'message': 'Notification marked as read.', 'is_read': True})
