from django.db import models
from abstract_model.base_model import BaseModel

class Region(BaseModel):
    name = models.CharField(max_length=255, verbose_name="Название")

    def __str__(self):
        return self.name
    
    class Meta:
        verbose_name = "Регион"
        verbose_name_plural = "Регионы"
        ordering = ("-created_at",)

class Town(BaseModel):
    region = models.ForeignKey(Region, on_delete=models.CASCADE, related_name="district", verbose_name="Регион")
    name = models.CharField(max_length=255, verbose_name="Название")

    def __str__(self):
        return self.name
    
    class Meta:
        verbose_name = "Город"
        verbose_name_plural = "Города"
        ordering = ("-created_at",)

class News(BaseModel):
    pass

class Event(BaseModel):
    pass