from django.db import models
from abstract_model.base_model import BaseModel
from authentication.models import User
from base.models import Region, Town
from ckeditor.fields import RichTextField
from ckeditor_uploader.fields import RichTextUploadingField
from django.db import transaction

REQUEST_CHOICES = (
    ("pending", "Pending"),
    ("accepted", "Accepted"),
    ("rejected", "Rejected"),
)

TOURNAMENT_STATUS_CHOICES = (
    ("upcoming", "Upcoming"),
    ("ongoing", "Ongoing"),
    ("finished", "Finished")
)    

CHAMPIONSHIP_FORMAT_CHOICES = (
    ("double_round_robin", "DOUBLE ROUND ROBIN"),
)

class ChampionshipFormat(BaseModel):
    name = models.CharField(choices=CHAMPIONSHIP_FORMAT_CHOICES, default=CHAMPIONSHIP_FORMAT_CHOICES, verbose_name="Название")
    description = RichTextUploadingField(verbose_name="Описание")

    def __str__(self):
        return str(self.id)
    
    class Meta:
        verbose_name = "Формат чемпионата"
        verbose_name_plural = "Форматы чемпионатов"
        ordering = ("-created_at",)


class Championship(BaseModel):
    organizer = models.ForeignKey(User, on_delete=models.CASCADE, related_name="championships", verbose_name="Организатор")

    region = models.ForeignKey(Region, on_delete=models.CASCADE, related_name="tournament_region", verbose_name="Регион")
    town = models.ForeignKey(Town, on_delete=models.CASCADE, blank=True, null=True, related_name="tournament_town", verbose_name="Город")
    format = models.CharField(choices=CHAMPIONSHIP_FORMAT_CHOICES, default="double_round_robin", verbose_name="Формат чемпионата")

    
    name = models.CharField(max_length=255, verbose_name="Название турнира")
    description = models.TextField(default="", blank=True, verbose_name="Описание турнира")
    logo_url = models.ImageField(upload_to="championships/", verbose_name="Логотип чемпионата")
    start_date = models.DateField(verbose_name="Дата начала")
    end_date = models.DateField(verbose_name="Дата окончания")
    status = models.CharField(choices=TOURNAMENT_STATUS_CHOICES, default="upcoming", verbose_name="Статус чемпионата")

    def __str__(self):
        return self.name
    
    class Meta:
        verbose_name = "Чемпионат"
        verbose_name_plural = "Чемпионаты"
        ordering = ("-created_at",)

class Group(BaseModel):
    championship = models.ForeignKey(Championship, on_delete=models.CASCADE, verbose_name="Чемпионат")
    name = models.CharField(max_length=50, verbose_name="Название группы")

    def __str__(self):
        return self.name
    
    class Meta:
        verbose_name = "Группа"
        verbose_name_plural = "Группы"
        ordering = ("-created_at",)

class Club(BaseModel):
    admin = models.ForeignKey(User, related_name="club_admin", on_delete=models.CASCADE, verbose_name="Администратор")
    members = models.ManyToManyField(User, related_name="club_members", blank=True, verbose_name="Члены клуба")
    championships = models.ManyToManyField(Championship, related_name="club_championships", blank=True, verbose_name="Чемпионаты")
    region = models.ForeignKey(Region, on_delete=models.CASCADE, related_name="club_region", verbose_name="Регион")
    town = models.ForeignKey(Town, on_delete=models.CASCADE, related_name="club_town", verbose_name="Город")
    group = models.ForeignKey(Group, on_delete=models.SET_NULL, null=True, blank=True, verbose_name="Группа")

    name = models.CharField(max_length=255, verbose_name="Название клуба")
    logo_url = models.ImageField(upload_to="clubs/", verbose_name="Логотип клуба")
    description = models.TextField(default="", blank=True, verbose_name="Описание клуба")
    rating = models.FloatField(default=0, verbose_name="Рейтинг клуба")

    def __str__(self):
        return self.name
    
    class Meta:
        verbose_name = "Клуб"
        verbose_name_plural = "Клубы"
        ordering = ("-created_at",)

class Match(BaseModel):
    host_club = models.ForeignKey(Club, on_delete=models.CASCADE, related_name="host_club", verbose_name="Домашняя команда")
    guest_club = models.ForeignKey(Club, on_delete=models.CASCADE, related_name="guest_club", verbose_name="Гостевая команда")
    championship = models.ForeignKey(Championship, on_delete=models.CASCADE, related_name="matches", verbose_name="Чемпионат")
    match_date = models.DateTimeField(verbose_name="Дата матча")
    stadium = models.CharField(max_length=255, verbose_name="Стадион")
    host_team_score = models.PositiveIntegerField(default=0, verbose_name="Счет домашней команды")
    guest_team_score = models.PositiveIntegerField(default=0, verbose_name="Счет гостевой команды")
    yellow_card_players = models.ManyToManyField(User, related_name="yellow_card_players", blank=True, verbose_name="Игроки с желтой карточкой")
    red_card_players = models.ManyToManyField(User, related_name="red_card_players", blank=True, verbose_name="Игроки с красной карточкой")
    is_completed = models.BooleanField(default=False, verbose_name="Матч завершен")

    def __str__(self):
        return f"{self.host_club.name} vs {self.guest_club.name}"
    
    class Meta:
        verbose_name = "Матч"
        verbose_name_plural = "Матчи"
        ordering = ("-match_date",)


class MatchDateChangeRequest(BaseModel):
    match = models.ForeignKey(Match, on_delete=models.CASCADE, related_name='date_change_requests', verbose_name="Матч")
    club = models.ForeignKey(Club, on_delete=models.CASCADE, related_name='date_change_requests', verbose_name="Клуб")
    requested_date = models.DateTimeField(verbose_name="Запрошенная дата матча")
    status = models.CharField(max_length=10, choices=REQUEST_CHOICES, default="pending", verbose_name="Статус запроса")

    def __str__(self):
        return f"Request by {self.club.name} for match {self.match.id} on {self.requested_date}"

    class Meta:
        verbose_name = "Запрос на изменение даты матча"
        verbose_name_plural = "Запросы на изменение даты матчей"
        ordering = ("-created_at",)

class ClubRating(BaseModel):
    club = models.ForeignKey(Club, on_delete=models.CASCADE, related_name="club_ratings", verbose_name="Клуб")
    championship = models.ForeignKey(Championship, on_delete=models.CASCADE, related_name="championship_ratings", verbose_name="Чемпионат")
    position = models.PositiveIntegerField(default=0,  editable=False, verbose_name="Позиция")
    points = models.PositiveIntegerField(default=0, editable=False, verbose_name="Очки")
    matches_played = models.PositiveIntegerField(default=0, verbose_name="Проведенные матчи")
    wins = models.PositiveIntegerField(default=0, verbose_name="Победы")
    draws = models.PositiveIntegerField(default=0, verbose_name="Ничьи")
    losses = models.PositiveIntegerField(default=0, verbose_name="Поражения")
    goals_scored = models.PositiveIntegerField(default=0, verbose_name="Забитые голы")
    goals_conceded = models.PositiveIntegerField(default=0, verbose_name="Пропущенные голы")
    goal_difference = models.IntegerField(default=0, editable=False, verbose_name="Разница мячей")

    def __str__(self):
        return self.club.name
    
    def save(self, *args, update_positions=True, **kwargs):
        self.points = self.wins * 3 + self.draws
        self.goal_difference = self.goals_scored - self.goals_conceded
        super().save(*args, **kwargs)
        if update_positions:
            self.update_positions()

    def update_positions(self):
        with transaction.atomic():
            ratings = ClubRating.objects.filter(championship=self.championship)
            for rating in ratings:
                new_points = rating.wins * 3 + rating.draws
                new_goal_diff = rating.goals_scored - rating.goals_conceded
                if rating.points != new_points or rating.goal_difference != new_goal_diff:
                    # Prevent recursion by setting update_positions=False
                    rating.points = new_points
                    rating.goal_difference = new_goal_diff
                    rating.save(update_fields=['points', 'goal_difference'], update_positions=False)

            ordered_ratings = ratings.order_by('-points', '-goal_difference', '-goals_scored')
            for idx, rating in enumerate(ordered_ratings, start=1):
                if rating.position != idx:
                    rating.position = idx
                    rating.save(update_fields=['position'], update_positions=False)
    
    class Meta:
        verbose_name = "Рейтинг клуба"
        verbose_name_plural = "Рейтинги клубов"
        ordering = ("-points",)

class UserToClubRequest(BaseModel):
    user = models.ForeignKey(User, on_delete=models.CASCADE, related_name="requested_user", verbose_name="Пользователь")
    club = models.ForeignKey(Club, on_delete=models.CASCADE, related_name="club_requested", verbose_name="Клуб")
    status = models.CharField(choices=REQUEST_CHOICES, default="pending", verbose_name="Статус")

    def __str__(self):
        return f"{self.user.full_name} - {self.club.name}"
    
    class Meta:
        verbose_name = "Запрос на вступление в клуб"
        verbose_name_plural = "Запросы на вступление в клубы"
        ordering = ("-created_at",)


class ClubToChampionshipRequest(BaseModel):
    club = models.ForeignKey(Club, on_delete=models.CASCADE, related_name="requested_club", verbose_name="Клуб")
    championship = models.ForeignKey(Championship, on_delete=models.CASCADE, related_name="requested_championship", verbose_name="Чемпионат")
    status = models.CharField(choices=REQUEST_CHOICES, default="pending", verbose_name="Статус")

    def __str__(self):
        return f"{self.club.name} - {self.championship.name}"
    
    class Meta:
        verbose_name = "Запрос на вступление в чемпионат"
        verbose_name_plural = "Запросы на вступление в чемпионаты"
        ordering = ("-created_at",)
        unique_together = (
            ("club", "championship")
        )

