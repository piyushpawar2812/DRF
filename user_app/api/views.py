from rest_framework import serializers
from rest_framework.decorators import api_view,authentication_classes
from rest_framework.response import Response
from rest_framework import status
from rest_framework.authtoken.models import Token
from rest_framework.authentication import TokenAuthentication


from user_app.api.serializer import RegisterSerializer
from user_app import models



@api_view(['POST',])
@authentication_classes([TokenAuthentication])
def logout_view(request):
    if request.method=='POST':
        request.user.auth_token.delete()
        return Response(status=status.HTTP_200_OK)




@api_view(['POST',])
def registration_view(request):
    if request.method=='POST':
        serializer=RegisterSerializer(data= request.data)
        if serializer.is_valid():
            serializer.save()
            return Response(serializer.data)
    