from django.shortcuts import render
import requests
from django.http import JsonResponse
from rest_framework.decorators import api_view
from django.utils.crypto import get_random_string
import time
import uuid
from .utils import get_random_song
from collections import Counter
import random
#from django.core.cache import cache
from transformers import AutoTokenizer, AutoModelForSeq2SeqLM

API_TOKEN = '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'
MAX_RETRIES = 3 
RETRY_DELAY = 5 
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

def analyze_emotion(request):
    if request.method == 'GET':
        request_id = str(uuid.uuid4())
        if 'moods' not in request.session:
            request.session['moods'] = []
        if 'test' not in request.session:
            request.session['test'] = []

        text = request.GET.get('text', '')
        # request_id = str(time.time())
        headers = {
            'Authorization': f'Bearer {API_TOKEN}'
        }

        payload = {
            'inputs': text,
        }
        
        api_url = 'https://api-inference.huggingface.co/models/mrm8488/t5-base-finetuned-emotion'

        try:
            response = requests.post(api_url, headers=headers, json=payload)
            
            if response.status_code == 200:
                emotion_response = response.json()[0]['generated_text']
                print(emotion_response)
                request.session['moods'].append({'id': request_id, 'mood': emotion_response})
                request.session['moods'] = sorted(request.session['moods'], key=lambda x: x['id'])
                request.session.modified = True
                request.session.save()
                print(request.session['moods'])
                return JsonResponse({'moods': request.session['moods']})
            elif response.status_code == 503:
                print(f"Model loading")
                # Parse the estimated time from the API response and wait
                estimated_time = response.json().get('estimated_time', 30)  # Provide a default in case it's not available
                time.sleep(estimated_time)
                # After waiting, make a new request with wait_for_model set to True
                params = {'wait_for_model': True}
                response = requests.post(api_url, headers=headers, json=payload, params=params)
                if response.status_code == 200:
                    emotion_response = response.json()[0]['generated_text']
                    print(emotion_response)
                    request.session['moods'].append({'id': request_id, 'mood': emotion_response})
                    request.session['moods'] = sorted(request.session['moods'], key=lambda x: x['id'])
                    request.session.modified = True
                    request.session.save()
                    print(request.session['moods'])
                    return JsonResponse({'moods': request.session['moods']})
                else:
                    return JsonResponse({'error': 'Error after waiting for model'}, status=response.status_code)
            else:
                # Log non-200 responses for further inspection
                print(f"Error from Hugging Face API: {response.status_code}")
                print(f"Response content: {response.content}")  # This will give you the error message from the API
                return JsonResponse({'error': 'Error from external API'}, status=response.status_code)

        except Exception as e:
            # Log the exception details to help with debugging
            print(f"Exception occurred: {str(e)}")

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
            
def get_database_songs(request):
    if 'moods' in request.session and len(request.session['moods']) == 4:
        moods_gathered = [mood['mood'] for mood in request.session['moods'][:4]]
        song_selections = get_random_song(moods_gathered)

        # If the moods collected for some reason (very uncommon) are less than 4, add based on the most
        # common mood that was gathered or a random from that list if no common. Then get the song for it.
        while len(song_selections) < 4:
            mood_counts = Counter(moods_gathered)
            # Will return the most common mood or a random one if there is no most common mood
            common_mood = mood_counts.most_common(1)[0][0]
            more_songs_for_mood = get_random_song([common_mood])
            song_selections.extend(more_songs_for_mood)
            moods_gathered.append(common_mood)

        request.session['song_recommendations'] = song_selections
        request.session.modified = True
        return JsonResponse(song_selections, safe=False)
    
    else: 
        return JsonResponse({'error': 'Not enough moods collected yet'}, status=400)

def reset_moods(request):
    # This view resets the mood states
    sender = 'user_' + get_random_string(8)
    request.session['moods'] = []
    request.session['test'] = []
    request.session['username'] = sender
    return JsonResponse({'status': 'Moods reset'})

# renders an HTML template, chat.html.
def chat_view(request):
    return render(request, 'chat.html')