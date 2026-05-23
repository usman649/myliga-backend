from modeltranslation.translator import TranslationOptions,translator
from .models import Championship, News, Tournament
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

class TournamentTranslationOptions(TranslationOptions):
    fields = ('title', 'description')
translator.register(Tournament, TournamentTranslationOptions)