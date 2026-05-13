# Create your views here.

from django.shortcuts import render
from django.http import JsonResponse,HttpResponseNotFound
from django.shortcuts import get_object_or_404

from rest_framework.response import Response
from rest_framework import status
from rest_framework.decorators import api_view
from rest_framework.views import APIView
from rest_framework.authentication import BasicAuthentication,SessionAuthentication,TokenAuthentication
from rest_framework.permissions import IsAuthenticated,AllowAny,IsAdminUser
from rest_framework import mixins
from rest_framework import generics,viewsets
from rest_framework.exceptions import ValidationError
from rest_framework_simplejwt.authentication import JWTAuthentication
from rest_framework.throttling import AnonRateThrottle,UserRateThrottle

from .api_auth.serializer import CarSerializer,ShowroomSerializer,ReviewSerializer
from .api_auth.permissions import AdminReadOnlyPermission,ReviewUserReadonlyPermission
from .api_auth.throtteling import ReviewDetailThrottel,ReviewListThrottel
from .models import *
from .api_auth.paginations import ReviewListPagination,ReviewCursorPagination

''' model view set gives us get post delete update without so long code'''

class showroom_viewset(viewsets.ModelViewSet):
    queryset = ShowroomList.objects.all()
    serializer_class = ShowroomSerializer



class Review_Viewset(viewsets.ModelViewSet):
    queryset = Reviews.objects.all()
    serializer_class = ReviewSerializer
    
    
        # def list(self,request):
        #     queryset = ShowroomList.objects.all()
        #     serializer = ShowroomSerializer(queryset, many=True)
        #     return Response(serializer.data)
        
        # def retrieve(self,request,pk=None):
        #     queryset = ShowroomList.objects.all()
        #     user=get_object_or_404(queryset, pk=pk)
        #     serializer = ShowroomSerializer(user)
        #     return Response(serializer.data)
        






# class Showroom_View(APIView):
#     # authentication_classes=[BasicAuthentication]
#     # permission_classes=[IsAuthenticated]# allow only registered user
#     # permission_classes=[AllowAny]#Allow everyone
#     authentication_classes= [SessionAuthentication]
#     permission_classes= [IsAuthenticated]#Allow only admin user who have super admin role

#     def get(self, request):
#         showroomlist= ShowroomList.objects.all()
#         serializer= ShowroomSerializer(showroomlist,many=True)
#         return Response(serializer.data)
#     def post(self, request):
#         serializer= ShowroomSerializer(data=request.data)
#         if serializer.is_valid():
#             serializer.save()
#             return Response(serializer.data)
#         else:
#             return Response(serializer.errors)
        
""" we can use model mixin but can also be used generic view"""
class ReviewCreate(generics.CreateAPIView):
    serializer_class = ReviewSerializer

    def get_queryset(self):
        return Reviews.objects.all()

    def perform_create(self, serializer):
        pk=self.kwargs['pk']
        cars=CarList.objects.get(pk=pk)
        useredit=self.request.user
        review_queryset=Reviews.objects.filter(car=cars, apiuser=useredit)
        if review_queryset.exists():
            raise ValidationError("You have already Review")
        serializer.save(car=cars, apiuser=useredit)



class ReviewList(generics.ListAPIView):
    # queryset = Reviews.objects.all()
    serializer_class = ReviewSerializer
    # authentication_classes=[JWTAuthentication]
    authentication_classes=[TokenAuthentication]
    throttle_classes=[ReviewListThrottel,AnonRateThrottle]
    permission_classes=[IsAuthenticated]
    pagination_class=ReviewCursorPagination
    def get_queryset(self):
        
        pk=self.kwargs['pk']
        return Reviews.objects.filter(car=pk)
    

class ReviewDetails(generics.RetrieveUpdateDestroyAPIView):
    queryset = Reviews.objects.all()
    serializer_class = ReviewSerializer
    # authentication_classes=[TokenAuthentication]
    permission_classes=[IsAuthenticated]
    throttle_classes=[ReviewDetailThrottel,AnonRateThrottle]

    
    



#           Model_mixins for api
# class ReviewList(
#     mixins.ListModelMixin, 
#     mixins.CreateModelMixin, 
#     mixins.UpdateModelMixin,
#     generics.GenericAPIView
# ):
#     queryset = Reviews.objects.all()
#     serializer_class = ReviewSerializer

#     def get(self, request, *args, **kwargs):
#         return self.list(request, *args, **kwargs)

#     def post(self, request, *args, **kwargs):
#         return self.create(request, *args, **kwargs)
    
#     def put(self, request, *args, **kwargs):
#         return self.update(request, *args, **kwargs)
        
class Showroom_Details(APIView):
    def get(self,request,pk):
        try:
            showroomlist=ShowroomList.objects.get(pk=pk)
        except ShowroomList.DoesNotExist:
            return Response({'error':'Showroom Does not Exist'},status=status.HTTP_404_NOT_FOUND)
        serializer=ShowroomSerializer(showroomlist)
        return Response(serializer.data)
        
    def put(self,request,pk):
            showroomlist=ShowroomList.objects.get(pk=pk)
            serializer=ShowroomSerializer(showroomlist,data=request.data)
            if serializer.is_valid():
                serializer.save()
                return Response(serializer.data)
            else:
                return Response(serializer.errors,status=status.HTTP_404_NOT_FOUND)
            
    def delete(self,request,pk):
            showroomlist=ShowroomList.objects.get(pk=pk)
            showroomlist.delete()
            return Response({'resposne':'showroom delete'},status=status.HTTP_204_NO_CONTENT)

        
        


                       

            
            
        


# def Car_List_View(request):
#     cars = CarList.objects.all()
#     data = {
#         'cars': list(cars.values()),
#     }
#     return JsonResponse(data)


# def Car_details_View(request, pk):
#     try:
#         car = CarList.objects.get(pk=pk)
#         data = {
#             'name': car.name,
#             'description': car.description,
#             'active': car.active
#         }
#         return JsonResponse(data)
#     except CarList.DoesNotExist:
#         return JsonResponse({'primary key error': 'Car not found'}, status=404)
        


@api_view(['GET','POST'])           #bydeafult get use in blank
def Car_detail_views(request):
    if request.method=='GET':
        car=CarList.objects.all()
        serializer=CarSerializer(car,many=True,context={'request': request})
        return Response(serializer.data)
    
    if request.method=='POST':
        try:
            serializer=CarSerializer(data=request.data)
            if serializer.is_valid():
                serializer.save()
                return Response(
                {"message": "Car created successfully", "data": serializer.data},
                status=status.HTTP_201_CREATED)
            else:
                return Response(
                {"message": "Validation failed", "errors": serializer.errors},
                status=status.HTTP_400_BAD_REQUEST)
        except Exception as e:
            return Response(
                {"message": "Something went wrong", "error": str(e)},
                status=status.HTTP_500_INTERNAL_SERVER_ERROR)
            


@api_view(['GET','PUT','DELETE'])
def Car_list_views(request,pk):
    if request.method=='GET':
        try:   
            car=CarList.objects.get(pk=pk)
        except:
            return Response({'error':'Car Does not Exist'},status=status.HTTP_404_NOT_FOUND)
        serializer=CarSerializer(car)
        return Response(serializer.data)
    try:
        car = CarList.objects.get(pk=pk)
    except CarList.DoesNotExist:
        return Response({'error': 'Car not found'}, status=status.HTTP_404_NOT_FOUND)

    if request.method == 'PUT':
        serializer = CarSerializer(car, data=request.data)
        if serializer.is_valid():
            serializer.save()
            return Response(serializer.data, status=status.HTTP_200_OK)
        return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)

    elif request.method == 'DELETE':
        car.delete()
        return Response({'message': 'Car deleted'}, status=status.HTTP_204_NO_CONTENT)

    


