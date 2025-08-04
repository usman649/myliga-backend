from django.db.models.signals import post_save
from django.dispatch import receiver
from tournament.models import Match, ClubRating

@receiver(post_save, sender=Match)
def update_club_ratings_on_match_save(sender, instance, created, **kwargs):
    if not instance.is_completed:
        return

    host_rating = ClubRating.objects.filter(
        club=instance.host_club, championship=instance.championship
    ).first()
    guest_rating = ClubRating.objects.filter(
        club=instance.guest_club, championship=instance.championship
    ).first()

    host_rating.matches_played += 1
    guest_rating.matches_played += 1

    host_rating.goals_scored += instance.host_team_score
    host_rating.goals_conceded += instance.guest_team_score

    guest_rating.goals_scored += instance.guest_team_score
    guest_rating.goals_conceded += instance.host_team_score

    if instance.host_team_score > instance.guest_team_score:
        host_rating.wins += 1
        guest_rating.losses += 1
    elif instance.host_team_score < instance.guest_team_score:
        guest_rating.wins += 1
        host_rating.losses += 1
    else:
        host_rating.draws += 1
        guest_rating.draws += 1

    host_rating.points = host_rating.wins * 3 + host_rating.draws
    guest_rating.points = guest_rating.wins * 3 + guest_rating.draws

    host_rating.goal_difference = host_rating.goals_scored - host_rating.goals_conceded
    guest_rating.goal_difference = guest_rating.goals_scored - guest_rating.goals_conceded

    host_rating.save()
    guest_rating.save()

    update_positions_for_championship(instance.championship)

def update_positions_for_championship(championship):
    ratings = ClubRating.objects.filter(championship=championship)
    ordered_ratings = ratings.order_by('-points', '-goal_difference', '-goals_scored')
    for idx, rating in enumerate(ordered_ratings, start=1):
        if rating.position != idx:
            rating.position = idx
            rating.save(update_fields=['position'])