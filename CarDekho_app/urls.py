from django.urls import path,include
from CarDekho_app import views
from rest_framework.routers import DefaultRouter

router=DefaultRouter()

router.register('showroom', views.showroom_viewset,basename='showroom')
router.register('reviewlist', views.Review_Viewset,basename='reviewlist')


urlpatterns = [

    path('',views.Car_detail_views,name="carList"),
    path('<int:pk>',views.Car_list_views,name="car-details"),
    # path('showroom/',views.Showroom_View.as_view(),name="showroom-list"),
    # path('showroom/<int:pk>',views.Showroom_Details.as_view(),name="showroom-details"),
    path('',include(router.urls)),

    # path('reviewlist/',views.ReviewList.as_view(),name='ReviewList'),
    # path('reviewlist/<int:pk>',views.ReviewDetails.as_view(),name='review-details'),

    path('showroom/<int:pk>/review-create',views.ReviewCreate.as_view(),name='ReviewCreate'),
    path('showroom/<int:pk>/review',views.ReviewList.as_view(),name='ReviewList'),
    path('showroom/review/<int:pk>',views.ReviewDetails.as_view(),name='ReviewDetails'),
]