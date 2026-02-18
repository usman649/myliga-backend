from ckeditor_uploader.fields import RichTextUploadingField
from django.utils import timezone
from django.conf import settings
from django.db import models
from abstract_model.base_model import BaseModel
from ckeditor.fields import RichTextField
from datetime import timedelta


class SubscriptionPlan(models.Model):
    class DurationChoices(models.TextChoices):
        ONE_TIME = "one_time", "ONE_TIME"
        ANNUAL = "year" ,"YEAR"
        BY_TOURNAMENT = "by_tournament", "BY_TOURNAMENT"
        FREE = "free", "FREE"
    name = models.CharField(max_length=100)
    duration= models.CharField(choices=DurationChoices.choices,blank=True, null=True,)
    price = models.DecimalField(max_digits=10, decimal_places=2)
    description = models.TextField(null=True, blank=True)

    def __str__(self):
        return self.name


class UserSubscription(models.Model):
    user = models.ForeignKey("authentication.User", on_delete=models.CASCADE)
    plan = models.ForeignKey(SubscriptionPlan, on_delete=models.CASCADE)

    start_date = models.DateTimeField(default=timezone.now)
    end_date = models.DateTimeField(null=True, blank=True)

    is_active = models.BooleanField(default=True)

    def save(self, *args, **kwargs):
        if not self.end_date and self.plan:
            durations_in_days = {
                "year": 365,
                "one_time": 30,
                "by_tournament": 15,
                "free": 7,
            }
            days_to_add = durations_in_days.get(self.plan.duration, 0)

            if days_to_add > 0:
                self.end_date = self.start_date + timedelta(days=days_to_add)

        super().save(*args, **kwargs)

    def __str__(self):
        return f"{self.user.full_name} - {self.plan.name}"


class Tournament(BaseModel):
    title = models.CharField(max_length=255)
    description = RichTextField(null=True)
    image = models.ImageField(upload_to="images/",verbose_name="Tournament Image", null=True)
    entry_fee = models.DecimalField(max_digits=12, decimal_places=2)
    start_date = models.DateTimeField()
    is_active = models.BooleanField(default=True)

    def __str__(self):
        return self.title

class TournamentParticipant(models.Model):
    user = models.ForeignKey("authentication.User", on_delete=models.CASCADE)
    tournament = models.ForeignKey(Tournament, on_delete=models.CASCADE)
    joined_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return f"{self.user.full_name} - {self.tournament.title}"


class Order(models.Model):
    class Status(models.TextChoices):
        PENDING = "pending", "Kutilmoqda"
        PAID = "paid", "To'langan"
        CANCELED = "canceled", "Bekor qilingan"

    ORDER_TYPES = (
        ('subscription', 'Obuna'),
        ('tournament', 'Turnir'),
    )

    order_type = models.CharField(max_length=30, choices=ORDER_TYPES)
    user = models.ForeignKey("authentication.User", on_delete=models.CASCADE)
    plan = models.ForeignKey(SubscriptionPlan, on_delete=models.CASCADE, null=True, blank=True)
    tournament = models.ForeignKey(Tournament, on_delete=models.SET_NULL, null=True, blank=True)
    amount = models.DecimalField(max_digits=12, decimal_places=2, null=True, blank=True)
    status = models.CharField(max_length=20, choices=Status.choices, default=Status.PENDING)

    created_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return f"Order {self.id} - {self.user.full_name}"

    def save(self, *args, **kwargs):
        if not self.amount and self.plan:
            self.amount = self.plan.price
        super().save(*args, **kwargs)





class Championship(BaseModel):
    title = models.CharField(max_length=100,verbose_name="Championship Title")
    description =  RichTextField()
    image = models.ImageField(upload_to="images/",verbose_name="Championship Image")
    price = models.DecimalField(max_digits=12,decimal_places=2, default=0.00)


    def __str__(self):
        return self.title

    class Meta:
        ordering = ['-created_at']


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
