from django.db import models
from .utils import validate_number
from abstract_model.base_model import BaseModel

GENDER_CHOICES = (
    ('M', 'Male'),
    ('F', 'Female')
)

USER_ROLE_CHOICES = (
    ('trainer', 'Trainer'),
    ('sportsman', 'Sportsman'),
)

class User(BaseModel):
    class RegionChoices(models.TextChoices):
        TASHKENT_CITY = "tashkent_city", "Toshkent shahri"
        TASHKENT = "tashkent", "Toshkent viloyati"
        SAMARKAND = "samarkand", "Samarqand viloyati"
        FERGANA = "fergana", "Farg‘ona viloyati"
        ANDIJAN = "andijan", "Andijon viloyati"
        NAMANGAN = "namangan", "Namangan viloyati"
        BUKHARA = "bukhara", "Buxoro viloyati"
        NAVOI = "navoi", "Navoiy viloyati"
        KASHKADARYA = "kashkadarya", "Qashqadaryo viloyati"
        SURKHANDARYA = "surkhandarya", "Surxondaryo viloyati"
        JIZZAKH = "jizzakh", "Jizzax viloyati"
        SIRDARYA = "sirdarya", "Sirdaryo viloyati"
        KHOREZM = "khorezm", "Xorazm viloyati"
        QORAQALPOGISTON = "karakalpakstan", "Qoraqalpog‘iston Respublikasi"


    telegram_id = models.BigIntegerField(unique=True, verbose_name="Telegram ID", null=True)
    full_name = models.CharField(max_length=255, verbose_name="Полное имя", blank=True, null=True)
    phone_number = models.CharField(max_length=14, validators=[validate_number], verbose_name="Номер телефона")
    image = models.ImageField(upload_to="users/", blank=True, null=True, verbose_name="Изображение")
    town = models.CharField(max_length=255, blank=True, null=True, verbose_name="Город")
    birth_date = models.DateField(blank=True, null=True, verbose_name="Дата рождения")

    region_choices = models.CharField(max_length=50, choices=RegionChoices.choices, null=True, blank=True)
    gender = models.CharField(max_length=50, choices=GENDER_CHOICES, null=True, blank=True)
    weight = models.IntegerField(blank=True, null=True)
    degree = models.CharField(max_length=255,null=True, blank=True)
    role = models.CharField(max_length=50,choices=USER_ROLE_CHOICES, null=True, blank=True)
    trainer = models.ForeignKey('self', on_delete=models.SET_NULL, null=True, blank=True,
                                related_name='trainer_student', limit_choices_to={'role': 'trainer'},)




    def __str__(self):
        return self.full_name if self.full_name else self.phone_number

    class Meta:
        verbose_name = "Пользователь"
        verbose_name_plural = "Пользователи"
        ordering = ("-created_at",)

    @property
    def is_authenticated(self):
        return True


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


