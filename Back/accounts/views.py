from rest_framework.decorators import api_view, permission_classes
from rest_framework.permissions import IsAuthenticated
from rest_framework.response import Response
from rest_framework import status
from django.shortcuts import get_object_or_404
from django.contrib.auth import get_user_model

User = get_user_model()

from .serializers import UserSerializer
from allauth.socialaccount.providers.google.views import GoogleOAuth2Adapter
from allauth.socialaccount.providers.oauth2.client import OAuth2Client
from dj_rest_auth.registration.views import SocialLoginView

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
