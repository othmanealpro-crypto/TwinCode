from django.db import models

class Auteur(models.Model):
    nom = models.CharField(max_length=80)

class Livre(models.Model):
    titre = models.CharField(max_length=120)
    annee = models.IntegerField()
    auteur = models.ForeignKey(Auteur, on_delete=models.CASCADE)
