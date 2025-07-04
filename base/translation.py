from modeltranslation.translator import translator, TranslationOptions
from .models import Region, Town, News

class RegionOptions(TranslationOptions):
    fields = (
        "name",
    )

class TownOptions(TranslationOptions):
    fields = (
        "name",
    )

class NewsOptions(TranslationOptions):
    fields = (
        "title",
        "short_description",
        "description"
    )

translator.register(Region, RegionOptions)
translator.register(Town, TownOptions)
translator.register(News, NewsOptions)