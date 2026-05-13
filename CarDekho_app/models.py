from django.db import models
from django.core.validators import RegexValidator
from django.core.validators import MaxValueValidator,MinValueValidator
from django.contrib.auth.models import User


# Create your models here.
class ShowroomList (models.Model):
    ShowRoomName=models.CharField(max_length=50)
    ShowRoomLoc=models.CharField(max_length=100)
    ShowRoomWeb=models.URLField(max_length=100)

    def __str__(self):
        return self.ShowRoomName

class CarList(models.Model):
    name=models.CharField(max_length=50)
    description=models.CharField(max_length=100)
    active=models.BooleanField(default=False)
    chasisnumber=models.CharField(max_length=50,blank=True,null=True,validators=[RegexValidator(
                regex=r'^[A-Za-z0-9]*$',
                message='Chasis number must be letters and numbers only.'
            )
        ])#or i can use validators=[alphanumberic] becuase i defined afucntion in my serializer.py
    carprice = models.DecimalField(max_digits=20, decimal_places=2, blank=True, null=True)
    showroom=models.ForeignKey(ShowroomList,on_delete=models.CASCADE,related_name="Showrroom",null=True)#many-to-one relationship

    def __str__(self):
        return self.name

#for car Review purpose by user

class Reviews(models.Model):
    apiuser=models.ForeignKey(User,on_delete=models.CASCADE)
    ratings=models.IntegerField(validators=[MaxValueValidator,MinValueValidator])
    comments=models.CharField(max_length=200,null=True)
    car=models.ForeignKey(CarList,on_delete=models.CASCADE,related_name='reviews',null=True)
    created_at=models.DateTimeField(auto_now_add=True)
    updated_at=models.DateTimeField(auto_now=True)

    def __str__(self):
        return "The rating of " + self.car.name + ":--" + str(self.ratings)