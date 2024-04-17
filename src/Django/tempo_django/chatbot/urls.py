from django.urls import path
from . import views
from .views import test_page

urlpatterns = [
    # maps any requests that go to the /chat/ URL to the chatbot_response view from views.py. 
    # This is the endpoint that the JavaScript $.post function sends data to.
    path('chat/', views.chatbot_response, name='chatbot_response'),
    path('trigger_rasa_rule/', views.trigger_rasa_rule, name='trigger_rasa_rule'),
    path('analyze_emotion/', views.analyze_emotion, name='analyze_emotion'),
    path('get_database_songs/', views.get_database_songs, name='get_database_songs'),
    path('get_spotify_link/', views.get_spotify_link, name='get_spotify_link'),
    path('', views.chat_view, name='chat_view'),
    path('tests', test_page, name='test_page'),
]