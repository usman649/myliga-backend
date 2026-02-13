from modeltranslation.translator import TranslationOptions,translator
from .models import Championship, News
from  authentication.models import User

class UserTranslationOptions(TranslationOptions):
    fields = ( 'town' ,)

translator.register(User, UserTranslationOptions)

class ChampionshipTranslationOptions(TranslationOptions):
    fields = ('title', 'description')
translator.register(Championship, ChampionshipTranslationOptions)

class NewsTranslationOptions(TranslationOptions):
    fields = ('title', 'description')
translator.register(News, NewsTranslationOptions)