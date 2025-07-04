from modeltranslation.translator import translator, TranslationOptions
from .models import Championship, Club, ChampionshipFormat

class ChampionshipFormatOptions(TranslationOptions):
    fields = (
        "name",
        "description"
    )
    
translator.register(ChampionshipFormat, ChampionshipFormatOptions)