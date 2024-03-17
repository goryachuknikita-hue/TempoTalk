from django.shortcuts import render
import requests
from django.http import JsonResponse
from rest_framework.decorators import api_view
from django.utils.crypto import get_random_string
#from django.core.cache import cache
#from transformers import AutoTokenizer, AutoModelWithLMHead

API_TOKEN = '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'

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

'''
def get_model():
    model = cache.get('emotion_model')
    if model is None:
        model = AutoModelWithLMHead.from_pretrained("mrm8488/t5-base-finetuned-emotion")
        cache.set('emotion_model', model, None)  # None timeout means cache forever
    return model

def get_tokenizer():
    tokenizer = cache.get('emotion_tokenizer')
    if tokenizer is None:
        tokenizer = AutoTokenizer.from_pretrained("mrm8488/t5-base-finetuned-emotion")
        cache.set('emotion_tokenizer', tokenizer, None)
    return tokenizer
'''
def analyze_emotion(request):
    if request.method == 'GET':
        text = request.GET.get('text', '')
        
        headers = {
            'Authorization': f'Bearer {API_TOKEN}'
        }
        payload = {
            'inputs': text
        }
        # The URL of the Hugging Face API endpoint for the model
        api_url = 'https://api-inference.huggingface.co/models/mrm8488/t5-base-finetuned-emotion'
        
        # Make the POST request to the Hugging Face API
        response = requests.post(api_url, headers=headers, json=payload)
        
        if response.status_code == 200:
            # Extract the emotion text from the response
            emotion_response = response.json()[0]['generated_text']
            print(emotion_response)
            # Return the emotion as a JSON response
            return JsonResponse({'emotion': emotion_response})
        else:
            return JsonResponse({'error': 'Error processing the request'}, status=500)

# renders an HTML template, chat.html.
def chat_view(request):
    return render(request, 'chat.html')

'''
input_ids = tokenizer.encode(text + '</s>', return_tensors='pt')

        output = model.generate(input_ids=input_ids,
               max_length=2)
  
        dec = [tokenizer.decode(ids) for ids in output]
        label = dec[0]
        print(label)
        return JsonResponse({'emotion': label})
'''