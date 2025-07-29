from django.db.models.signals import post_save
from django.dispatch import receiver
from .models import Notification
from tournament.models import Match
from authentication.models import User

@receiver(post_save, sender=Match)
def match_finished_notification(sender, instance, created, **kwargs):
    if not created and instance.is_completed is True:
        clubs = [instance.host_club, instance.guest_club]
        users = User.objects.filter(club_members__in=clubs).distinct()
        for user in users:
            Notification.objects.create(
                type="match_finished",
                user=user,
                message={
                    "uz": f"Sizning klubingiz ishtirok etgan {instance.championship.name} musobaqasidagi o'yini tugadi: {instance.host_club.name} vs {instance.guest_club.name}, hisob: {instance.host_team_score} - {instance.guest_team_score}",
                    "ru": f"Завершился матч в чемоионате {instance.championship.name} с участием вашего клуба: {instance.host_club.name} против {instance.guest_club.name}, счёт: {instance.host_team_score} - {instance.guest_team_score}",
                    "en": f"The match in {instance.championship.name} championship with your club has ended: {instance.host_club.name} vs {instance.guest_club.name}, score: {instance.host_team_score} - {instance.guest_team_score}",
                }
            )
