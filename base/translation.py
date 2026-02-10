from modeltranslation.translator import TranslationOptions,translator
from .models import Championship
from  authentication.models import User

class UserTranslationOptions(TranslationOptions):
    fields = ( 'town' ,)

translator.register(User, UserTranslationOptions)

class ChampionshipTranslationOptions(TranslationOptions):
    fields = ('title', 'description')
translator.register(Championship, ChampionshipTranslationOptions)