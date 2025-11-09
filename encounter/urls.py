from django.urls import path
from .views import index, random_encounter


app_name = 'encounter'

urlpatterns = [
    path('', index, name="index"),
    path('random/', random_encounter, name="random_encounter"),
]