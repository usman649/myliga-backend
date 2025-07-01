from tournament.serializers import ChampionshipClubRatingSerializer
from django.core.paginator import Paginator
from django.db.models import Count

def get_championship_clubs_paginator(context: dict, response_data ,page: int, page_size: int):
    total_count = response_data.aggregate(total_count=Count('id'))['total_count']
    paginator = Paginator(response_data, page_size)
    championship_clubs_page = paginator.get_page(page)

    responses = {
        "totalElements": total_count,
        "totalPages": paginator.num_pages,
        "size": page_size,
        "number": page,
        "numberOfElements": len(championship_clubs_page),
        "first": not championship_clubs_page.has_previous(),
        "last": not championship_clubs_page.has_next(),
        "empty": total_count == 0,
        "content": ChampionshipClubRatingSerializer(championship_clubs_page, many=True, context=context).data,
    }
    return responses