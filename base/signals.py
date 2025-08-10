from django.db.models.signals import post_save
from django.dispatch import receiver
from .models import Notification
from tournament.models import Match, UserToClubRequest, ClubToChampionshipRequest, Championship, MatchDateChangeRequest
from authentication.models import User
from utils.send_notification import send_notification_to_user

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
                },
            )
            send_notification_to_user(
                user_id=user.id, 
                message_body={
                    "uz": f"Sizning klubingiz ishtirok etgan {instance.championship.name} musobaqasidagi o'yini tugadi: {instance.host_club.name} vs {instance.guest_club.name}, hisob: {instance.host_team_score} - {instance.guest_team_score}",
                    "ru": f"Завершился матч в чемоионате {instance.championship.name} с участием вашего клуба: {instance.host_club.name} против {instance.guest_club.name}, счёт: {instance.host_team_score} - {instance.guest_team_score}",
                    "en": f"The match in {instance.championship.name} championship with your club has ended: {instance.host_club.name} vs {instance.guest_club.name}, score: {instance.host_team_score} - {instance.guest_team_score}",
                }
            )

@receiver(post_save, sender=UserToClubRequest)
def user_to_club_notification(sender, instance, created, **kwargs):
    if created and instance.status == "pending":
        admin = instance.club.admin
        Notification.objects.create(
            type="user_to_club",
            user=admin,
            message={
                "uz": f"{instance.user.full_name} klubingizga qo'shilish uchun so'rov yubordi.",
                "ru": f"{instance.user.full_name} отправил(а) запрос на вступление в ваш клуб.",
                "en": f"{instance.user.full_name} has requested to join your club.",
            },
            object_id=instance.id
        )
        send_notification_to_user(
            user_id=admin.id,
            message_body={
                "uz": f"{instance.user.full_name} klubingizga qo'shilish uchun so'rov yubordi.",
                "ru": f"{instance.user.full_name} отправил(а) запрос на вступление в ваш клуб.",
                "en": f"{instance.user.full_name} has requested to join your club.",
            }
        )
    
    elif not created:
        if instance.status == "accepted":
            Notification.objects.create(
                type="user_to_club",
                user=instance.user,
                message={
                    "uz": f"Sizning {instance.club.name} klubiga qo'shilish so'rovingiz admin tomonidan qabul qilindi.",
                    "ru": f"Ваша заявка на вступление в клуб {instance.club.name} была одобрена администратором.",
                    "en": f"Your request to join the club {instance.club.name} has been accepted by the admin.",
                },
                object_id=instance.id
            )
            send_notification_to_user(
                user_id=instance.user.id,
                message_body={
                    "uz": f"Sizning {instance.club.name} klubiga qo'shilish so'rovingiz admin tomonidan qabul qilindi.",
                    "ru": f"Ваша заявка на вступление в клуб {instance.club.name} была одобрена администратором.",
                    "en": f"Your request to join the club {instance.club.name} has been accepted by the admin.",
                }
            )
        elif instance.status == "rejected":
            Notification.objects.create(
                type="user_to_club",
                user=instance.user,
                message={
                    "uz": f"Sizning {instance.club.name} klubiga qo'shilish so'rovingiz admin tomonidan rad etildi.",
                    "ru": f"Ваша заявка на вступление в клуб {instance.club.name} была отклонена администратором.",
                    "en": f"Your request to join the club {instance.club.name} has been declined by the admin.",
                },
                object_id=instance.id
            )
            send_notification_to_user(
                user_id=instance.user.id,
                message_body={
                    "uz": f"Sizning {instance.club.name} klubiga qo'shilish so'rovingiz admin tomonidan rad etildi.",
                    "ru": f"Ваша заявка на вступление в клуб {instance.club.name} была отклонена администратором.",
                    "en": f"Your request to join the club {instance.club.name} has been declined by the admin.",
                }
            )


@receiver(post_save, sender=ClubToChampionshipRequest)
def club_to_championship_notification(sender, instance, created, **kwargs):
    if created and instance.status == "pending":
        organizer = instance.championship.organizer
        Notification.objects.create(
            type="club_to_championship",
            user=organizer,
            message={
                "uz": f"{instance.club.name} klubi {instance.championship.name} chempionatiga qo'shilish uchun so'rov yubordi.",
                "ru": f"Клуб {instance.club.name} отправил запрос на участие в чемпионате {instance.championship.name}.",
                "en": f"The club {instance.club.name} has requested to join the championship {instance.championship.name}.",
            },
            object_id=instance.id
        )
        send_notification_to_user(
            user_id=organizer.id,
            message_body={
                "uz": f"{instance.club.name} klubi {instance.championship.name} chempionatiga qo'shilish uchun so'rov yubordi.",
                "ru": f"Клуб {instance.club.name} отправил запрос на участие в чемпионате {instance.championship.name}.",
                "en": f"The club {instance.club.name} has requested to join the championship {instance.championship.name}.",
            }
        )
    elif not created:
        admin = instance.club.admin
        if instance.status == "accepted":
            Notification.objects.create(
                type="club_to_championship",
                user=admin,
                message={
                    "uz": f"Sizning {instance.club.name} klubingizning {instance.championship.name} chempionatiga qo'shilish so'rovi tashkilotchi tomonidan qabul qilindi.",
                    "ru": f"Заявка вашего клуба {instance.club.name} на участие в чемпионате {instance.championship.name} была одобрена организатором.",
                    "en": f"Your club {instance.club.name}'s request to join the championship {instance.championship.name} has been accepted by the organizer.",
                },
                object_id=instance.id
            )
            send_notification_to_user(
                user_id=admin.id,
                message_body={
                    "uz": f"Sizning {instance.club.name} klubingizning {instance.championship.name} chempionatiga qo'shilish so'rovi tashkilotchi tomonidan qabul qilindi.",
                    "ru": f"Заявка вашего клуба {instance.club.name} на участие в чемпионате {instance.championship.name} была одобрена организатором.",
                    "en": f"Your club {instance.club.name}'s request to join the championship {instance.championship.name} has been accepted by the organizer.",
                }
            )
        elif instance.status == "rejected":
            Notification.objects.create(
                type="club_to_championship",
                user=admin,
                message={
                    "uz": f"Sizning {instance.club.name} klubingizning {instance.championship.name} chempionatiga qo'shilish so'rovi tashkilotchi tomonidan rad etildi.",
                    "ru": f"Заявка вашего клуба {instance.club.name} на участие в чемпионате {instance.championship.name} была отклонена организатором.",
                    "en": f"Your club {instance.club.name}'s request to join the championship {instance.championship.name} has been declined by the organizer.",
                },
                object_id=instance.id
            )
            send_notification_to_user(
                user_id=admin.id,
                message_body={
                    "uz": f"Sizning {instance.club.name} klubingizning {instance.championship.name} chempionatiga qo'shilish so'rovi tashkilotchi tomonidan rad etildi.",
                    "ru": f"Заявка вашего клуба {instance.club.name} на участие в чемпионате {instance.championship.name} была отклонена организатором.",
                    "en": f"Your club {instance.club.name}'s request to join the championship {instance.championship.name} has been declined by the organizer.",
                }
            )


@receiver(post_save, sender=Championship)
def new_championship_notification(sender, instance, created, **kwargs):
    if created:
        admins = User.objects.filter(club_admin__isnull=False).distinct()
        for admin in admins:
            Notification.objects.create(
                type="new_championship",
                user=admin,
                message={
                    "uz": f"Yangi chempionat uchun ro'yxatdan o'tish boshlandi: {instance.name} — so'rov yuboring!",
                    "ru": f"Открыта регистрация на новый чемпионат: {instance.name} — отправьте заявку!",
                    "en": f"Registration for the new championship {instance.name} is open — send a request!"
                },
                object_id=instance.id
            )
            send_notification_to_user(
                user_id=admin.id,
                message_body={
                    "uz": f"Yangi chempionat uchun ro'yxatdan o'tish boshlandi: {instance.name} — so'rov yuboring!",
                    "ru": f"Открыта регистрация на новый чемпионат: {instance.name} — отправьте заявку!",
                    "en": f"Registration for the new championship {instance.name} is open — send a request!"
                }
            )

@receiver(post_save, sender=MatchDateChangeRequest)
def match_date_change_request_notification(sender, instance, created, **kwargs):
    if created and instance.status == "pending":
        match = instance.match
        championship_organizer = match.championship.organizer
        Notification.objects.create(
            type="match_date_change",
            user=championship_organizer,
            message={
                "uz": f"{instance.club.name} klubi {match.host_club.name} vs {match.guest_club.name} o'yini uchun sanani {instance.requested_date} ga o'zgartirish so'rovi yubordi.",
                "ru": f"{instance.club.name} клуб отправил запрос на перенос даты матча {match.host_club.name} vs {match.guest_club.name} на {instance.requested_date}.",
                "en": f"{instance.club.name} club has sent a request to reschedule the match {match.host_club.name} vs {match.guest_club.name} to {instance.requested_date}.",
            },
            object_id=instance.id
        )
        send_notification_to_user(
            user_id=championship_organizer.id,
            message_body={
                "uz": f"{instance.club.name} klubi {match.host_club.name} vs {match.guest_club.name} o'yini uchun sanani {instance.requested_date} ga o'zgartirish so'rovi yubordi.",
                "ru": f"{instance.club.name} клуб отправил запрос на перенос даты матча {match.host_club.name} vs {match.guest_club.name} на {instance.requested_date}.",
                "en": f"{instance.club.name} club has sent a request to reschedule the match {match.host_club.name} vs {match.guest_club.name} to {instance.requested_date}.",
            }
        )

    elif not created:
        if instance.status == "accepted":
            club_admin = instance.club.admin
            Notification.objects.create(
                type="match_date_change",
                user=club_admin,
                message={
                    "uz": f"Sizning {instance.match.host_club.name} vs {instance.match.guest_club.name} o'yini uchun sanani {instance.requested_date} ga o'zgartirish so'rovingiz qabul qilindi.",
                    "ru": f"Ваш запрос на перенос даты матча {instance.match.host_club.name} vs {instance.match.guest_club.name} на {instance.requested_date} был принят.",
                    "en": f"Your request to reschedule the match {instance.match.host_club.name} vs {instance.match.guest_club.name} to {instance.requested_date} has been accepted.",
                },
                object_id=instance.id
            )
            send_notification_to_user(
                user_id=club_admin.id,
                message_body={
                    "uz": f"Sizning {instance.match.host_club.name} vs {instance.match.guest_club.name} o'yini uchun sanani {instance.requested_date} ga o'zgartirish so'rovingiz qabul qilindi.",
                    "ru": f"Ваш запрос на перенос даты матча {instance.match.host_club.name} vs {instance.match.guest_club.name} на {instance.requested_date} был принят.",
                    "en": f"Your request to reschedule the match {instance.match.host_club.name} vs {instance.match.guest_club.name} to {instance.requested_date} has been accepted.",
                }
            )

        elif instance.status == "rejected":
            club_admin = instance.club.admin
            Notification.objects.create(
                type="match_date_change",
                user=club_admin,
                message={
                    "uz": f"Sizning {instance.match.host_club.name} vs {instance.match.guest_club.name} o'yini uchun sanani {instance.requested_date} ga o'zgartirish so'rovingiz rad etildi.",
                    "ru": f"Ваш запрос на перенос даты матча {instance.match.host_club.name} vs {instance.match.guest_club.name} на {instance.requested_date} был отклонён.",
                    "en": f"Your request to reschedule the match {instance.match.host_club.name} vs {instance.match.guest_club.name} to {instance.requested_date} has been rejected.",
                },
                object_id=instance.id
            )
            send_notification_to_user(
                user_id=club_admin.id,
                message_body={
                    "uz": f"Sizning {instance.match.host_club.name} vs {instance.match.guest_club.name} o'yini uchun sanani {instance.requested_date} ga o'zgartirish so'rovingiz rad etildi.",
                    "ru": f"Ваш запрос на перенос даты матча {instance.match.host_club.name} vs {instance.match.guest_club.name} на {instance.requested_date} был отклонён.",
                    "en": f"Your request to reschedule the match {instance.match.host_club.name} vs {instance.match.guest_club.name} to {instance.requested_date} has been rejected.",
                }
            )
