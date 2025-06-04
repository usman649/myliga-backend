from django.db import models
from abstract_model.base_model import BaseModel
from authentication.models import User
from base.models import Region, Town
from ckeditor.fields import RichTextField
from ckeditor_uploader.fields import RichTextUploadingField

TOURNAMENT_FORMAT_CHOICES = (
    ("group", "Group"),
    ("elimination", "Elimination"),
)

class Championship(BaseModel):
    organizer = models.ForeignKey(User, on_delete=models.CASCADE, related_name="championships", verbose_name="Организатор")

    region = models.ForeignKey(Region, on_delete=models.CASCADE, related_name="tournament_region", verbose_name="Регион")
    town = models.ForeignKey(Town, on_delete=models.CASCADE, related_name="tournament_town", verbose_name="Город")
    
    name = models.CharField(max_length=255, verbose_name="Название турнира")
    description = RichTextUploadingField(blank=True, null=True, verbose_name="Описание турнира")
    rules = RichTextField(blank=True, null=True, verbose_name="Правила турнира")
    participants_quantity = models.PositiveIntegerField(default=0, verbose_name="Количество участников")
    championship_format = models.CharField(choices=TOURNAMENT_FORMAT_CHOICES, default="group", verbose_name="Формат чемпионата")
    start_date = models.DateField(verbose_name="Дата начала")
    end_date = models.DateField(verbose_name="Дата окончания")

    def __str__(self):
        return self.name
    
    class Meta:
        verbose_name = "Чемпионат"
        verbose_name_plural = "Чемпионаты"
        ordering = ("-created_at",)

class Club(BaseModel):
    members = models.ManyToManyField(User, related_name="clubs", blank=True, null=True, verbose_name="Члены клуба")
    region = models.ForeignKey(Region, on_delete=models.CASCADE, related_name="club_region", verbose_name="Регион")
    town = models.ForeignKey(Town, on_delete=models.CASCADE, related_name="club_town", verbose_name="Город")

    name = models.CharField(max_length=255, verbose_name="Название клуба")
    logo = models.ImageField(upload_to="clubs/", blank=True, null=True, verbose_name="Логотип клуба")
    description = RichTextUploadingField(blank=True, null=True, verbose_name="Описание клуба")
    rating = models.PositiveIntegerField(default=0, verbose_name="Рейтинг клуба")

    def __str__(self):
        return self.name
    
    class Meta:
        verbose_name = "Клуб"
        verbose_name_plural = "Клубы"
        ordering = ("-created_at",)
        unique_together = (
            ("name", "region", "town")
        )

class Match(BaseModel):
    home_club = models.ForeignKey(Club, on_delete=models.CASCADE, related_name="home_club", verbose_name="Домашняя команда")
    away_club = models.ForeignKey(Club, on_delete=models.CASCADE, related_name="away_club", verbose_name="Гостевая команда")
    championship = models.ForeignKey(Championship, on_delete=models.CASCADE, related_name="matches", verbose_name="Чемпионат")
    match_date = models.DateTimeField(verbose_name="Дата матча")
    home_team_score = models.PositiveIntegerField(default=0, verbose_name="Счет домашней команды")
    away_team_score = models.PositiveIntegerField(default=0, verbose_name="Счет гостевой команды")
    yellow_card_players = models.ManyToManyField(User, related_name="yellow_card_players", blank=True, verbose_name="Игроки с желтой карточкой")
    red_card_players = models.ManyToManyField(User, related_name="red_card_players", blank=True, verbose_name="Игроки с красной карточкой")

    def __str__(self):
        return f"{self.home_club.name} vs {self.away_club.name}"
    
    class Meta:
        verbose_name = "Матч"
        verbose_name_plural = "Матчи"
        ordering = ("-match_date",)