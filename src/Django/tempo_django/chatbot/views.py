from django.shortcuts import render
import requests
from django.http import JsonResponse
from rest_framework.decorators import api_view

@api_view(['POST'])
def chatbot_response(request):
    message = request.data.get('message')
    if message:
        response = requests.post(
            'http://localhost:5005/webhooks/rest/webhook',   # Rasa server URL
            json={"message": message}
        )
        return JsonResponse(response.json(), safe=False)
    return JsonResponse({"error": "No message provided"}, status=400)

def chat_view(request):
    return render(request, 'chat.html')