from django.db import models
from abstract_model.base_model import BaseModel
from ckeditor_uploader.fields import RichTextUploadingField
from authentication.models import User

NOTIFICATION_TYPE_CHOICE = (
    ("match_finished", "MATCH_FINISHED"),
    ("user_to_club", "USER_TO_CLUB"),
    ("club_to_championship", "CLUB_TO_CHAMPIONSHIP"),
    ("new_championship", "NEW_CHAMPIONSHIP"),
    ("match_date_change", "MATCH_DATE_CHANGE")
)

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
    title = models.CharField(max_length=255, verbose_name="Заголовок")
    description = RichTextUploadingField(verbose_name="Описание")
    image = models.ImageField(upload_to="news/", verbose_name="Изображение")
    is_active = models.BooleanField(default=True, verbose_name="Активно")

    def __str__(self):
        return self.title
    
    class Meta:
        verbose_name = "Новость"
        verbose_name_plural = "Новости"
        ordering = ("-created_at",)

class Event(BaseModel):
    title = models.CharField(max_length=255, verbose_name="Заголовок")
    short_description = models.TextField(verbose_name="Краткое описание")
    description = RichTextUploadingField(verbose_name="Описание")
    image = models.ImageField(upload_to="events/", verbose_name="Изображение")
    start_date = models.DateTimeField(verbose_name="Дата начала")
    end_date = models.DateTimeField(verbose_name="Дата окончания")

    def __str__(self):
        return self.title
    
    class Meta:
        verbose_name = "Событие"
        verbose_name_plural = "События"
        ordering = ("-created_at",)


class Notification(BaseModel):
    type = models.CharField(choices=NOTIFICATION_TYPE_CHOICE, verbose_name="Тип уведомления")
    user = models.ForeignKey(User, on_delete=models.CASCADE, related_name="notification", verbose_name="Пользователь")
    message = models.JSONField(verbose_name="Сообщение")
    object_id = models.PositiveIntegerField(null=True, blank=True, verbose_name="ID связанного объекта")
    is_read = models.BooleanField(default=False, verbose_name="Прочитано")

    def __str__(self):
        return str(self.id)
    
    class Meta:
        verbose_name = "Уведомление"
        verbose_name_plural = "Уведомления"
        ordering = ("-created_at",)


class Logo(BaseModel):
    image = models.ImageField(upload_to="logo/", verbose_name="Логотип")
    is_active = models.BooleanField(default=True, verbose_name="Активно")

    def __str__(self):
        return str(self.id)
    
    class Meta:
        verbose_name = "Логотип"
        verbose_name_plural = "Логотипы"
        ordering = ("-created_at",)

class ChampionshipLogo(BaseModel):
    image = models.ImageField(upload_to="championships/logos/", verbose_name="Логотип чемпионата")
    is_active = models.BooleanField(default=True, verbose_name="Активно")

    def __str__(self):
        return str(self.id)
    
    class Meta:
        verbose_name = "Логотип чемпионата"
        verbose_name_plural = "Логотипы чемпионатов"
        ordering = ("-created_at",)