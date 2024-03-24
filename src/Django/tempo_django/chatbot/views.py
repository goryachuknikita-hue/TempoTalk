from django.shortcuts import render
import requests
from django.http import JsonResponse
from rest_framework.decorators import api_view
from django.utils.crypto import get_random_string
import time
import uuid
import random
#from django.core.cache import cache
from transformers import AutoTokenizer, AutoModelForSeq2SeqLM

API_TOKEN = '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'
MAX_RETRIES = 3 
RETRY_DELAY = 5 
INITIAL_BACKOFF = 1  # Initial backoff interval in seconds
BACKOFF_FACTOR = 2  # Factor by which to multiply the backoff interval each retry
#tokenizer = AutoTokenizer.from_pretrained("mrm8488/t5-base-finetuned-emotion")
#model = AutoModelForSeq2SeqLM.from_pretrained("mrm8488/t5-base-finetuned-emotion")

# receives messages from the frontend and forwards these messages to a Rasa chatbot server.
@api_view(['POST'])
def chatbot_response(request):
    message = request.data.get('message')
    if message:
        # the code makes an HTTP POST request to the Rasa server's webhook endpoint 
        # It sends a JSON payload containing the message from the user.
        sender = request.session['username']
        response = requests.post(
            'http://localhost:5005/webhooks/rest/webhook',   # Rasa server URL
            json={"sender": sender, "message": message}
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
        sender = request.session['username']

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
def exponential_backoff(retry_count):
    # Calculate the backoff interval with a random jitter
    return INITIAL_BACKOFF * (BACKOFF_FACTOR ** retry_count) * random.uniform(0.8, 1.2)

def analyze_emotion(request):
    if request.method == 'GET':
        request_id = str(uuid.uuid4())
        # Right after generating the request_id
        print(f"Generated new request_id: {request_id}")

        if 'moods' not in request.session:
            request.session['moods'] = []
            request.session['retries'] = 0

        text = request.GET.get('text', '')
        # request_id = str(time.time())
        headers = {
            'Authorization': f'Bearer {API_TOKEN}'
        }

        payload = {
            'inputs': text
        }
        
        api_url = 'https://api-inference.huggingface.co/models/mrm8488/t5-base-finetuned-emotion'

        retries = request.session.get('retries', 0)
        while retries < MAX_RETRIES:
            try:
                response = requests.post(api_url, headers=headers, json=payload)
                
                if response.status_code == 200:
                    emotion_response = response.json()[0]['generated_text']
                    print(emotion_response)
                    request.session['moods'].append({'id': request_id, 'mood': emotion_response})
                    request.session.modified = True
                    request.session['retries'] = 0
                    request.session['moods'].sort(key=lambda x: x['id'])
                    print(request.session['moods'])
                    return JsonResponse({'emotion': emotion_response, 'request_id': request_id})
                elif response.status_code == 503:
                    print(f"Model loading")
                    backoff_time = exponential_backoff(retries)
                    time.sleep(backoff_time)
                    retries += 1
                    #estimated_time = response.json().get("estimated_time", RETRY_DELAY)
                    #print(f"Model loading, retrying after {estimated_time} seconds...")
                    #return analyze_emotion_with_retry(request, request_id)
                    #time.sleep(estimated_time)
                    #retries += 1
                else:
                    # Log non-200 responses for further inspection
                    print(f"Error from Hugging Face API: {response.status_code}")
                    print(f"Response content: {response.content}")  # This will give you the error message from the API
                    return JsonResponse({'error': 'Error from external API'}, status=response.status_code)

            except Exception as e:
                # Log the exception details to help with debugging
                print(f"Exception occurred: {str(e)}")
                if retries >= MAX_RETRIES - 1:
                    break
                    #return JsonResponse({'error': 'Error processing the request'}, status=500)
                backoff_time = exponential_backoff(retries)
                time.sleep(backoff_time)
                retries += 1  # Increment retry counter

        request.session['retries'] = 0  # Reset retries count after max retries are reached
        request.session.modified = True
        #request.session['moods'].sort(key=lambda x: x[0])
        #request.session.modified = True
        #request.session['moods'] = [mood[1] for mood in request.session['moods']]
        #request.session.modified = True

        return JsonResponse({'moods': request.session['moods']})
    else:
        return JsonResponse({'error': 'Invalid request method'}, status=405)


'''
def analyze_emotion(request):
    if request.method == 'GET':
        retries = 0
        while retries < MAX_RETRIES:
            if 'moods' not in request.session:
                request.session['moods'] = []

            text = request.GET.get('text', '')

            input_ids = tokenizer.encode(text, return_tensors='pt')
            output = model.generate(input_ids=input_ids,
               max_length=2)
            
            dec = [tokenizer.decode(ids) for ids in output]
            label = dec[0]
            print(label)
            request.session['moods'].append(label)
            print(request.session['moods'])
            request.session.modified = True
            return label
'''
            
def reset_moods(request):
    # This view resets the mood states
    sender = 'user_' + get_random_string(8)
    request.session['moods'] = []
    request.session['username'] = sender
    return JsonResponse({'status': 'Moods reset'})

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