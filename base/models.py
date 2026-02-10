from django.db import models
from abstract_model.base_model import BaseModel
from ckeditor.fields import RichTextField

class Championship(BaseModel):
    title = models.CharField(max_length=100,verbose_name="Championship Title")
    description =  RichTextField()
    image = models.ImageField(upload_to="images/",verbose_name="Championship Image")




    def __str__(self):
        return self.title

    class Meta:
        ordering = ['-created_at']