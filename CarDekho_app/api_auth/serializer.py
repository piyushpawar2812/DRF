from rest_framework import serializers
from ..models import CarList,ShowroomList,Reviews





    
'''---------------------------------Beginning of model.serializer based crud---------------------------------'''

class ReviewSerializer(serializers.ModelSerializer):
     apiuser=serializers.StringRelatedField(read_only=True)
     
     class Meta:
          model=Reviews
          exclude=('car',)
        #   fields="__all__"


class CarSerializer(serializers.ModelSerializer):
    Discounted_Price = serializers.SerializerMethodField()
    reviews=serializers.StringRelatedField(many=True)

    class Meta:
        model = CarList

        fields = "__all__"  
        # or we can user['id','name','description','active','chasisnumber','carprice']
        #exclude=is use to exclude the perticular fields

    def get_Discounted_Price(self, object):
        if object.carprice is not None:
             return object.carprice - 5000 
        return None
    
    #Field LEVEL ValidAtion
    def validated_carprice(self,value):   # we use price as value we can also use Name and (,Name)
            if value<=20000.00:
                raise serializers.ValidationError("Price must be Greater Than 20000 Rs.")
            print('value')
            return value
    
    
#OBJECT LEVEL VALIDATION
    def validate(self,data):
            if data['name']==data['description']:
                raise serializers.ValidationError("Name and Description can not same")
            return data
    
class ShowroomSerializer(serializers.ModelSerializer):
    #  Showrroom=CarSerializer(many=True,read_only=True)# Its Showing by Showroom 
    #  Showrroom=serializers.StringRelatedField(many=True)#string that you passed in models it will showing like that
    #  Showrroom=serializers.PrimaryKeyRelatedField(many=True,read_only=True)  #primary keywise car showing
     Showrroom=serializers.PrimaryKeyRelatedField(
        many=True,
        read_only=True
    )#It will create a link of every car detail by click on that the perticular car will be open in tab
     class Meta:
          model=ShowroomList
          fields="__all__"



'''---------------------------------Beginning of serializer based crud-----------------------------------'''

# def alphanumberic(value):
#     if not str(value).isalnum():
#         raise serializers.ValidationError("number must contains Number and Aplphabet")

# class CarSerializer(serializers.Serializer):
#     id=serializers.IntegerField(read_only=True)
#     name=serializers.CharField()
#     description=serializers.CharField()
#     active=serializers.BooleanField(read_only=False,default=True)
#     chasisnumber=serializers.CharField(validators=[alphanumberic])
#     carprice=serializers.DecimalField(max_digits=20, decimal_places=2)

#     def create(self,validated_data):
#         return CarList.objects.create(**validated_data)
    
#     def update(self,instance,validated_data):
#         instance.name=validated_data.get('name',instance.name)
#         instance.description=validated_data.get('description',instance.description)
#         if 'active' in validated_data:
#             instance.active = validated_data['active']
#         instance.chasisnumber=validated_data.get('chasisnumber',instance.chasisnumber)
#         instance.carprice=validated_data.get('carprice',instance.carprice)
#         instance.save()
#         return instance

'''----------------------end of serializer based crud------------------'''



        
    
        
    
    
    

