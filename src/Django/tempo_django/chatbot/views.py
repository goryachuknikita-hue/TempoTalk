from django.shortcuts import render
import requests
from django.http import JsonResponse
from rest_framework.decorators import api_view
from django.utils.crypto import get_random_string

# receives messages from the frontend and forwards these messages to a Rasa chatbot server.
@api_view(['POST'])
def chatbot_response(request):
    message = request.data.get('message')
    if message:
        # the code makes an HTTP POST request to the Rasa server's webhook endpoint 
        # It sends a JSON payload containing the message from the user.
        response = requests.post(
            'http://localhost:5005/webhooks/rest/webhook',   # Rasa server URL
            json={"message": message}
        )
        # The response from the Rasa server is directly returned to the client as a JsonResponse.
        return JsonResponse(response.json(), safe=False)
    return JsonResponse({"error": "No message provided"}, status=400)

@api_view(['POST'])
def trigger_rasa_rule(request):
    # Extract intent that should trigger the rule
    # This intent should be sent from your frontend in the POST request body
    intent = request.data.get('intent')

    # Check if the intent is provided
    if intent:
        # Define the message format that Rasa's webhook expects
        message = '/{}'.format(intent)
        sender = 'user_' + get_random_string(8)

        # Make the HTTP POST request to the Rasa server's webhook endpoint
        response = requests.post(
            'http://localhost:5005/webhooks/rest/webhook',
            json={"sender": sender, "message": message}
        )

        # Return the response from the Rasa server
        return JsonResponse(response.json(), safe=False)

    # If no intent provided, return an error message
    return JsonResponse({"error": "No intent provided"}, status=400)
    
# renders an HTML template, chat.html.
def chat_view(request):
    return render(request, 'chat.html')
