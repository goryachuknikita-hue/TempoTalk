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

# https://developer.spotify.com/documentation/web-api/reference/search
# https://stackoverflow.com/questions/50394196/spotify-public-search-api
class Spotify:
    def __init__(self, client_id, client_secret):
        self.client_id = client_id
        self.client_secret = client_secret
        self.auth_url = 'https://accounts.spotify.com/api/token'
        self.search_url = 'https://api.spotify.com/v1/search'
        self.token = self.get_spotify_token()

    def get_spotify_token(self):
        response = requests.post(self.auth_url, {
            'grant_type': 'client_credentials',
            'client_id': self.client_id,
            'client_secret': self.client_secret,
        })

        return response.json().get('access_token')
    
    def song_search(self, songs_to_search):
        song_info = {}
        
        for song_details in songs_to_search:
            params = {
                'q': song_details,
                'type': 'track',
                'limit': 1
            }
            headers = {'Authorization': f'Bearer {self.token}'}
            response = requests.get(self.search_url, headers=headers, params=params)
            results = response.json().get('tracks', {}).get('items', [])
        
            if results:
                track = results[0]
                album = track['album']
                image_url = album['images'][0]['url'] if album['images'] else None
                song_info[song_details] = {
                    'song_url': track['external_urls']['spotify'],
                    'image_url': image_url,
                    'duration': track['duration_ms']
                }
            else:
                song_info[song_details] = {
                'spotify_url': "Song not found."
            }

        print(song_info)
        return song_info


''' 
client_id = 'your_client_id'
client_secret = 'your_client_secret'
spotify_client = Spotify(client_id, client_secret)

songs_to_search = [
    ("bound 2", "Kanye West"),
    ("1train", "Asap Rocky"),
    ("I gotta feeling", "The Black Eyed Peas"),
    ("uptown funk", "Bruno Mars")
]

song_links = spotify_client.song_search(songs_to_search)
for song, link in song_links.items():
    print(f"{song}: {link}")
'''