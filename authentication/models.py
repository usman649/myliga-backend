from django.db import models
from .utils import validate_number
from abstract_model.base_model import BaseModel
import uuid

FIELD_POSITIONS_CHOICES = (
    ("goalkeeper", "Goalkeeper"),
    ("defender", "Defender"),
    ("midfielder", "Midfielder"),
    ("forward", "Forward"),
)

USER_ROLE_CHOICES = (
    ("player", "Player"),
    ("admin", "Admin"),
    ("organizer", "Organizer"),
)


class User(BaseModel):
    telegram_id = models.BigIntegerField(unique=True, verbose_name="Telegram ID")
    full_name = models.CharField(max_length=255, verbose_name="Полное имя", blank=True, null=True)
    phone_number = models.CharField(max_length=14, validators=[validate_number], verbose_name="Номер телефона")
    image = models.ImageField(upload_to="users/", blank=True, null=True, verbose_name="Изображение")
    town = models.CharField(max_length=255, blank=True, null=True, verbose_name="Город")
    birth_date = models.DateField(blank=True, null=True, verbose_name="Дата рождения")
    field_position = models.CharField(choices=FIELD_POSITIONS_CHOICES, default="goalkeeper", verbose_name="Позиция на поле")
    # role = models.CharField(choices=USER_ROLE_CHOICES, verbose_name="Роль", default="player")

    def __str__(self):
        return str(self.full_name)
    
    class Meta:
        verbose_name = "Пользователь"
        verbose_name_plural = "Пользователи"
        ordering = ("-created_at",)

class FcmToken(BaseModel):
    user = models.ForeignKey(User, on_delete=models.CASCADE, verbose_name="Пользователь")
    device_id = models.CharField(max_length=300, verbose_name="ID устройства")
    fcm_token = models.CharField(max_length=300, verbose_name="Фсм Токен")

    def __str__(self):
        return str(self.id)

    class Meta:
        verbose_name = "Фсм Токен"
        verbose_name_plural = "Фсм Токены"
        

class OTP(BaseModel):
    user = models.ForeignKey(User, on_delete=models.CASCADE, verbose_name="Пользователь")
    otp_code = models.IntegerField(verbose_name="ОТП код", unique=True)
    expire_at = models.DateTimeField(verbose_name="Время истечения", blank=True, null=True)
    is_used = models.BooleanField(default=False, verbose_name="Использован")

    def __str__(self):
        return self.user.phone_number

    class Meta:
        verbose_name = "ОТП"
        verbose_name_plural = "ОТП"