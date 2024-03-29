import requests
from .models import *
import random

# https://stackoverflow.com/questions/2354284/django-queries-how-to-filter-objects-to-exclude-id-which-is-in-a-list
def get_random_song(moods):
    selected_songs = []
    song_selections = []
    for mood_name in moods:
        mood = Mood.objects.get(name__iexact=mood_name)
        # querying the database for all Songs that are associated with a mood, but not including songs that have already been selected
        available_songs = Songs.objects.filter(moodsong__mood=mood).exclude(id__in=[song.id for song in selected_songs])

        if available_songs.exists():
            song = random.choice(available_songs)
            selected_songs.append(song)
            song_selections.append(f'{song.title} - {song.artist}')
            print(f'For {mood_name} mood: "{song.title}" by {song.artist}')
        else:
            print(f'Available_songs list doesnt exist')
            song_selections.append('No more unique songs available.')
    
    print(song_selections)
    return song_selections

'''
def get_spotify_token(client_id, client_secret):
    auth_url = 'https://accounts.spotify.com/api/token'
    response = requests.post(auth_url, {
        'grant_type': 'client_credentials',
        'client_id': client_id,
        'client_secret': client_secret,
    })
    return response.json().get('access_token')

def songSearch(token, songs_to_search):
    search_url = 'https://api.spotify.com/v1/search'
    song_urls = {}
    
    for song_details in songs_to_search.values():
        params = {
            'q': song_details,
            'type': 'track',
            'limit': 1
        }
    
        headers = {'Authorization': f'Bearer {token}'}

        response = requests.get(search_url, headers=headers, params=params)
        results = response.json().get('tracks', {}).get('items', [])
    
        if results:
            song_urls[song_details] = results[0]['external_urls']['spotify']
        else:
            song_urls[song_details] = "Song not found."

    return song_urls

songs_to_search = [
    ("bound 2", "Kanye west"),
    ("1train", "Asap Rocky"),
    ("I gotta feeling", "the black eyed peas"),
    ("uptown funk", "Bruno Mars")
]

   
moods = ['Joy', 'Joy', 'Sadness', 'Anger']
retrieved_songs = get_random_song(moods)
token = get_spotify_token('d1bdc36adc1d46cfbe78e8dcaa78e656', 'ab6b386f905a4aa7a396f4cc690487bd')
link = songSearch(token, retrieved_songs)
print(token)
print(link)
'''