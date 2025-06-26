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
    first_name = models.CharField(max_length=255, verbose_name="Имя")
    last_name = models.CharField(max_length=255, verbose_name="Фамилия")
    phone_number = models.CharField(max_length=14, validators=[validate_number], verbose_name="Номер телефона")
    password = models.CharField(verbose_name="Пароль")
    email = models.EmailField(verbose_name="Электронная почта", blank=True, null=True)
    image = models.ImageField(upload_to="users/", blank=True, null=True, verbose_name="Изображение")
    town = models.CharField(max_length=255, blank=True, null=True, verbose_name="Город")
    birth_date = models.DateField(blank=True, null=True, verbose_name="Дата рождения")
    field_position = models.CharField(choices=FIELD_POSITIONS_CHOICES, verbose_name="Позиция на поле", blank=True, null=True)
    role = models.CharField(choices=USER_ROLE_CHOICES, verbose_name="Роль", default="player")
    is_verified = models.BooleanField(default=False, verbose_name="Проверен")

    def __str__(self):
        return self.first_name + " " + self.last_name
    
    class Meta:
        verbose_name = "Пользователь"
        verbose_name_plural = "Пользователи"
        ordering = ("-created_at",)
        

class OTP(BaseModel):
    user = models.ForeignKey(User, on_delete=models.CASCADE, verbose_name="Пользователь")
    resend = models.BooleanField(default=False, verbose_name="Переотправить")
    otp_code = models.IntegerField(verbose_name="ОТП код")
    otp_key = models.CharField(default=uuid.uuid4, max_length=250, editable=False, unique=True, verbose_name="ОТП ключ")
    count_attempts = models.IntegerField(default=0, verbose_name="Количество попыток")
    expire_at = models.DateTimeField(blank=True, null=True, verbose_name="Истекает в")

    def __str__(self):
        return self.user.phone_number

    class Meta:
        verbose_name = "ОТП"
        verbose_name_plural = "ОТП"