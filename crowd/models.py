from django.db import models
from django.contrib.auth.models import AbstractUser
from django.conf import settings
from datetime import datetime
import uuid
# Create your models here.
class CustomUser(AbstractUser):
    img = models.ImageField(upload_to="images_1/",default="images.jpg")
    is_blocked = models.BooleanField(default=False)
    is_Statut =models.CharField(max_length=100)
    unique_id = models.CharField(max_length=50, unique=True, blank=True)

    def save(self, *args, **kwargs):
        if not self.unique_id:
            self.unique_id = self.generate_unique_id()
        super().save(*args, **kwargs)

    def generate_unique_id(self):
        # Génère un identifiant unique sous la forme souhaitée
        return f"Cr{uuid.uuid4().hex[:4]}.Ow{uuid.uuid4().hex[:5]}.D{uuid.uuid4().hex[:4]}"  

    def __str__(self) -> str:
        return self.email , self.username,self.img

class Campagne(models.Model):
    userE = models.ForeignKey(settings.AUTH_USER_MODEL,on_delete=models.CASCADE)
    titre = models.CharField(max_length=255)
    description = models.TextField(max_length=200)
    finance = models.CharField(max_length=20)
    date_fin = models.IntegerField()
    type_campagne=models.CharField(max_length=100)
    image = models.ImageField(upload_to="images/",default="images.jpg")
    statut = models.CharField(max_length=10,default ='active')
    def __str__(self) -> str:
        return self.titre, self.description, self.finance, self.date_fin, self.type_campagne, self.image
        
class Payement(models.Model):
    montant = models.CharField()
    userE = models.ForeignKey(settings.AUTH_USER_MODEL,on_delete=models.CASCADE)
    nom_complet = models.CharField(max_length=10)
    email =models.EmailField(max_length=100)
    detail_cart = models.CharField(max_length=20)
    def __str__(self) -> str:
        return self.nom_complet