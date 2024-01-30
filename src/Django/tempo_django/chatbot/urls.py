from django.urls import path
from . import views

urlpatterns = [
    path('chat/', views.chatbot_response, name='chatbot_response'),
    path('', views.chat_view, name='chat_view'),
]