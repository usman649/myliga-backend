from tournament.serializers import ClubChampionshipSerializer
from django.core.paginator import Paginator
from django.db.models import Count

def get_club_championships_paginator(context: dict, response_data ,page: int, page_size: int):
    total_count = response_data.aggregate(total_count=Count('id'))['total_count']
    paginator = Paginator(response_data, page_size)
    club_championships_page = paginator.get_page(page)

    responses = {
        "totalElements": total_count,
        "totalPages": paginator.num_pages,
        "size": page_size,
        "number": page,
        "numberOfElements": len(club_championships_page),
        "first": not club_championships_page.has_previous(),
        "last": not club_championships_page.has_next(),
        "empty": total_count == 0,
        "content": ClubChampionshipSerializer(club_championships_page, many=True, context=context).data,
    }
    return responses