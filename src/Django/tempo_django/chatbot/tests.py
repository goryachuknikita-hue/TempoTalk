from django.db import IntegrityError
from django.test import Client
import unittest
from django.urls import reverse
from unittest.mock import Mock, patch
from .views import *
from .models import *
from .utils import get_random_song
from django.http import JsonResponse
import json

# These links, webpages and videos were used for helping write the unit tests below.
# https://stackoverflow.com/questions/28817342/django-unittest-with-mock
# https://stackoverflow.com/questions/21982136/how-can-i-set-session-data-from-inside-a-django-test
# https://www.youtube.com/watch?v=N_HLNV2UQjg
# https://docs.python.org/3/library/unittest.mock.html#magicmock-and-magic-method-support
# https://www.toptal.com/python/an-introduction-to-mocking-in-python

# Class to test the get_database_songs function in views.py
# This function returns the songs from the databse based on the moods gathered that are in the session
# get_random_song is patched to control its behaviour during our tests
@patch("chatbot.views.get_random_song", autospec=True)
class TestGetDatabaseSongs(unittest.TestCase):

    # A client object is created to make http requests. 
    def setUp(self):
        self.client = Client()
    
    # Checks that the correct songs are returned when all 4 moods are present in the session
    def test_get_database_songs_all_moods(self, mock_get_random_song):
        # Sets up session data for testing and sets up the list moods in the session
        session = self.client.session
        session['moods'] = [{'id': '11111-111-111-1111111', 'mood': 'Joy'}, {'id': '222222-2222-2222-2222222', 'mood': 'Joy'}, {'id': '3333333-33333-3333-3333333', 'mood': 'Anger'}, {'id': '4444444-4444-444-4444444', 'mood': 'Joy'}]
        session.save()
        mock_get_random_song.return_value = ['Clap Your Hands - Lady Gaga', 'The Glory - Kanye West', 'Madman - Silverchair', 'Songbird - Oasis']
        
        response = self.client.get('/get_database_songs/')
        
        # Check function is called, the response is of status 200, the response has 4 songs and that it is equal to our mock return value
        self.assertTrue(mock_get_random_song.called)
        mock_get_random_song.assert_called_once_with(['Joy', 'Joy', 'Anger', 'Joy'])
        self.assertEqual(response.status_code, 200)
        self.assertEqual(len(session['moods']), 4)
        self.assertEqual(len(response.json()), 4)
        self.assertEqual(response.json(), mock_get_random_song.return_value)

    # Checks what happens when there is less than 4 moods in the session, in this case 3.
    def test_get_database_songs_with_3_moods(self, mock_get_random_song):
        # Sets up session data for testing and sets up the list moods in the session, in the case with 3 moods.
        session = self.client.session
        session['moods'] = [{'id': '11111-111-111-1111111', 'mood': 'Joy'}, {'id': '222222-2222-2222-2222222', 'mood': 'Joy'}, {'id': '3333333-33333-3333-3333333', 'mood': 'Anger'}]
        session.save()

        # Assigns a list of return values to the mocked get_random_song function for each consecutive call during this test.
        # It is to be called twice to make up for missing a 4th mood in the list
        mock_get_random_song.side_effect = [
            ['Clap Your Hands - Lady Gaga', 'The Glory - Kanye West', 'Madman - Silverchair'],
            ['Songbird - Oasis'],
        ]
            
        response = self.client.get('/get_database_songs/')

        expected_response = ['Clap Your Hands - Lady Gaga', 'The Glory - Kanye West', 'Madman - Silverchair', 'Songbird - Oasis']

        # Check the response is of status 200, the response has 4 songs, the get_random_song function is called twice,
        # The second call to the function is with Joy which returns the corresponding song and finally that the returned response is equal to what we expect. 
        self.assertEqual(response.status_code, 200)
        self.assertEqual(len(response.json()), 4)
        self.assertEqual(mock_get_random_song.call_count, 2)
        mock_get_random_song.assert_called_with(['Joy'])
        self.assertEqual(response.json(), expected_response)

    # Checks what happens when there is less than 4 moods in the session, in this case 2. Similar to the previous function.
    def test_get_database_songs_with_2_moods(self, mock_get_random_song):
        session = self.client.session
        session['moods'] = [{'id': '11111-111-111-1111111', 'mood': 'Joy'}, {'id': '3333333-33333-3333-3333333', 'mood': 'Anger'}]
        session.save()
        mock_get_random_song.side_effect = [
            ['Clap Your Hands - Lady Gaga', 'Madman - Silverchair'],
            ['Songbird - Oasis'],
            ['The Glory - Kanye West'],
        ]

        response = self.client.get('/get_database_songs/')

        expected_response = ['Clap Your Hands - Lady Gaga', 'Madman - Silverchair', 'Songbird - Oasis', 'The Glory - Kanye West']

        self.assertEqual(response.status_code, 200)
        self.assertEqual(len(response.json()), 4)
        self.assertEqual(mock_get_random_song.call_count, 3)
        mock_get_random_song.assert_called_with(['Joy'])
        self.assertEqual(response.json(), expected_response)

# Function to test the databse models that are a representation of our postgres database
class TestModels(unittest.TestCase):

    # Test a song object is created
    def test_model_songs(self):
        song = Songs.objects.create(title="Test Song", artist="Testing")

        # Checks that the string representation of the song matches "Test Song by Testing" and that the object is an instance of the Songs model
        self.assertEquals(str(song), 'Test Song by Testing')
        self.assertTrue(isinstance(song, Songs))

    #  Tests the creation of a MoodSong relationship, which links a song and a mood
    def test_model_moodsong(self):
        s = Songs.objects.create(title="Test Song", artist="Testing")
        m = Mood.objects.create(name='Sadness')

        mood_song = MoodSong.objects.create(song=s, mood=m)
        self.assertTrue(isinstance(mood_song, MoodSong))
    
    # This test ensures that deleting a song also deletes the associated MoodSong entry
    def test_cascade_delete_song(self):
        s = Songs.objects.create(title="Test Song", artist="Testing")
        m = Mood.objects.create(name='Sadness')

        # Checking for referential integrity with a cascade delete action
        mood_song = MoodSong.objects.create(song=s, mood =m)
        s.delete()
        with self.assertRaises(MoodSong.DoesNotExist):
            MoodSong.objects.get(pk=mood_song.pk)
    
    # Attempts to create a MoodSong without a song to test database integrity constraints
    def test_moodsong_without_song(self):
        m = Mood.objects.create(name='Sadness')

        with self.assertRaises(IntegrityError):
            MoodSong.objects.create(mood=m)

# This Tests the get_spofity function to make sure when 4 song names and artists are passed as strings,
# the correct items are returned from spotify. There will always be 4 songs passed to the function.            
@patch("chatbot.utils.Spotify", autospec=True)
class TestGetSpotifyLink(unittest.TestCase):

    # A client object is created to make http requests.
    def setUp(self):
        self.client = Client()
        

    def test_post_spotify_link (self, mock_spotify):
        # Mock the results to be returned from the song_search function within the Spotify class
        mock_spotify.return_value.song_search.return_value = {
            'These Days - Nico': {
                'song_url': 'https://open.spotify.com/track/3uCkIqD0VzQUijbs8WIizs', 
                'image_url': 'https://i.scdn.co/image/ab67616d0000b273b1235c0092f6658466e96819', 
                'duration': 210653 
            },
            'Alter Ego - Tame Impala': {
                'song_url': 'https://open.spotify.com/track/6SmV1Oo24nCZBPzIYkL4HZ', 
                'image_url': 'https://i.scdn.co/image/ab67616d0000b273176e82d09ac75d62810f0056',
                'duration': 287906
            },
            'Breathe Me - Sia': {
                'song_url': 'https://open.spotify.com/track/2Bo0hh0yoQReC4reJav5DT',
                'image_url': 'https://i.scdn.co/image/ab67616d0000b2736d915e88ca70c17d80051772', 
                'duration': 272066
            },
            'Smile at You - Fleetwood Mac': {
                'song_url': 'https://open.spotify.com/track/1oMHfIvmel8qvyshUWXaMT', 
                'image_url': 'https://i.scdn.co/image/ab67616d0000b273018780ada265fb01b9cc89e5',
                'duration': 272373
            }
            
        }

        # Define the song data that is to be sent to the Get_Spotify_Link function.
        post_data = {'songs': ['These Days - Nico', 'Alter Ego - Tame Impala', 'Breathe Me - Sia', 'Smile at You - Fleetwood Mac']}
        # Checks that a response of 200 is returned, ensures the response is of json format and that the responses content matches the mocked data above
        response = self.client.post('/get_spotify_link/', json.dumps(post_data), content_type='application/json')
        self.assertEqual(response.status_code, 200)
        self.assertIsInstance(response, JsonResponse)
        self.assertEqual(response.json(), mock_spotify.return_value.song_search.return_value)

# This tests the rendering of the chatbot html page so that when it is reloaded or opened, the moods session list is set
# along with the unique user id for the session
class TestChatView(unittest.TestCase):
    
    # A client object is created to make http requests.
    def setUp(self):
        self.client = Client()

    def test_chat_view(self):
        response = self.client.get(reverse('chat_view'))
        
        # Check the empty moods list was created along with the user ID
        self.assertEqual(response.status_code, 200)
        self.assertIn('moods', self.client.session)
        self.assertEqual(self.client.session['moods'], [])
        self.assertIn('username', self.client.session)
        self.assertTrue(self.client.session['username'].startswith('user_'))


# This tests the analyze_emotion function that categories the user's input into a mood. 
# Checks that moods are returned, the mood session list is updated and the 503 error is handled correctly
@patch("chatbot.views.requests.post", autospec=True)
class TestAnalyzeEmotion(unittest.TestCase):

    # A client object is created to make http requests.
    def setUp(self):
        self.client = Client()

    # This function tests the first time the function is called with the first user input being sent for mod analyses
    def test_valid_response_with_no_moods_in_session(self, mock_post):
        # Sets up session data for testing and sets up the list moods in the session, in the case an empty one
        session = self.client.session
        session['moods'] = []
        session.save()
        
        # Simulates a successful mock response
        mock_response = Mock(status_code=200)
        # Sets the mock to return this below:
        mock_response.json.return_value = [{'generated_text': 'Joy'}]
        # Assigns this mock response to be the return value of the mock_post function
        mock_post.return_value = mock_response

        response = self.client.get('/analyze_emotion/', {'text': 'I am feeling great!'})
        response_data = json.loads(response.content)

        # Checks if the moods is in the session, at the end it contains one item, the response status is 200
        # th 'id' value is returned from the function and that the returned mood is also 'Joy' as expected
        self.assertIn('moods', self.client.session)
        self.assertEqual(len(self.client.session['moods']), 1)
        self.assertEqual(response.status_code, 200)
        self.assertTrue('id' in response_data['moods'][0])
        self.assertEqual(response_data['moods'][0]['mood'], 'Joy')

    # This function tests when their was already a mood detected before, i.e.e the function is not called the for the first time.
    def test_valid_response_with_moods_in_session(self, mock_post):
        # Sets up session data for testing and sets up the list moods in the session, in the case with one mood being detected prior
        session = self.client.session
        session['moods'] = [{'id': '11111-111-111-1111111', 'mood': 'Joy'}]
        session.save()

        # Simulates a successful mock response
        mock_response = Mock(status_code=200)
        # Sets the mock to return this below:
        mock_response.json.return_value = [{'generated_text': 'Love'}]
        # Assigns this mock response to be the return value of the mock_post function
        mock_post.return_value = mock_response

        response = self.client.get('/analyze_emotion/', {'text': 'I love going to the cinema'})
        response_data = json.loads(response.content)

        # Checks if the moods is in the session, at the end it contains 2 items, the response status is 200
        # th 'id' value is returned from the function and that the returned mood is also 'Love' as expected
        self.assertIn('moods', self.client.session)
        self.assertEqual(len(self.client.session['moods']), 2)
        self.assertEqual(response.status_code, 200)
        self.assertTrue('id' in response_data['moods'][1])
        self.assertEqual(response_data['moods'][1]['mood'], 'Love')

    # This function checks if when calling the T5 model and a 503 error is returned, that it is handled correctly
    def test_model_loading_503(self, mock_post):
        session = self.client.session
        session['moods'] = []
        session.save()

        # Simulates a 503 error mock response
        first_response = Mock(status_code=503)
        first_response.json.return_value = {'estimated_time': 5}
        
        # After the 503 is caught, the function waits for the model to load. This simulates a successful wait after a second response call.
        second_response = Mock(status_code=200)
        # Sets the mock to return this below:
        second_response.json.return_value = [{'generated_text': 'Sadness'}]
        # Assigns a list of return values to the mocked post call for each consecutive call during this test.
        mock_post.side_effect = [first_response, second_response]

        response = self.client.get('/analyze_emotion/', {'text': 'I dont like it as much anymore'})
        response_data = json.loads(response.content)

        # Check that the expected return value is as mocked
        self.assertEqual(response.status_code, 200)
        self.assertEqual(response_data['moods'][0]['mood'], 'Sadness')

# This function tests the get_random_song function in utils.py. Checks to see that songs are returned correctly to a corresponding mood.
# Makes sures that there is also no duplicate and that the filtering of the database is correct.
class TestGetRandomSong(unittest.TestCase):
    
    # This function tests and verifies that songs retrieved by the get_random_song function correctly match specified moods
    def test_songs_match_moods(self):
        song_selections = get_random_song(["Joy", "Sadness"])

        # Checks that exactly two songs are returned
        self.assertEqual(len(song_selections), 2)

        for selection in song_selections:
            title, artist = selection.split(' - ')
            song = Songs.objects.get(title=title, artist=artist)
            # Checks if the song is associated with any mood in the database.
            songs_mood = Mood.objects.filter(moodsong__song=song)
            # Asserts that the song's associated moods include at least one of the specified moods ("Joy" or "Sadness").
            self.assertTrue(songs_mood.exists())
            self.assertTrue(songs_mood.filter(name__in=["Joy", "Sadness"]).exists())
    
    # Checks the functionality when there are duplicate moodes passed to the function
    def test_duplicate_moods(self):
        song_selections = get_random_song(["Anger", "Anger"])

        # Check that the two selections are distinct despite both being for "Anger"
        self.assertEqual(len(song_selections), 2)
        self.assertEqual(len(set(song_selections)), 2)

        anger_mood = Mood.objects.get(name="Anger")

        # For each song selection, it makes sure that there is a corresponding entry in the database linking the song with the "Anger" mood
        for selection in song_selections:
            title, artist = selection.split(' - ')
            song = Songs.objects.get(title=title, artist=artist)
            self.assertTrue(MoodSong.objects.filter(song=song, mood=anger_mood).exists())

    # Tests whether the sets of songs associated with different emotional tags ("Joy" and "Anger") are exclusive to each other
    def test_exclusion_of_selected_songs(self):
        song_selections_joy = get_random_song(["Joy", "Joy"])
        song_selections_anger = get_random_song(["Anger"])

        # retrieves the corresponding Song object from the database for each song returned in relation to the mood
        joy_songs = set()
        for selection in song_selections_joy:
            title, artist = selection.split(' - ')
            song = Songs.objects.get(title=title, artist=artist)
            joy_songs.add(song)

        # retrieves the corresponding Song object from the database for each song returned in relation to the mood
        anger_songs = set()
        for selection in song_selections_anger:
            title, artist = selection.split(' - ')
            song = Songs.objects.get(title=title, artist=artist)
            anger_songs.add(song)

        # This assertion checks that there is no song common between the joy_songs and anger_songs sets
        self.assertTrue(joy_songs.isdisjoint(anger_songs))

# This class is used for integration testing the interaction points of Django and Rasa
@patch('requests.post', autospec=True)
class TestIntegrationTesting(unittest.TestCase):

    # A client object is created to make http requests.
    def setUp(self):
        self.client = Client()

    # This simulates the interaction between Rasa and Django by mocking a post request
    def test_chatbot_interaction(self, mock_post):
        # Sets up session data for testing, specifically the user ID that is to be passed
        session = self.client.session
        session['username'] = 'user_27362781'
        session.save()

        # Simulate a random question that Rasa is to utter when the webhook endpoint is called.
        mock_post.return_value.json.return_value = {"responses": ["How has work been recently?"]}

        response = self.client.post('/chat/', {'message': 'My day has been good'}, content_type='application/json')

        # Checks user ID is in the session, the status code is 200, the response length is 1 and that the response is the same as expected.
        self.assertIn('username', self.client.session)
        self.assertEqual(response.status_code, 200)
        self.assertEqual(len(response.json()), 1)
        self.assertIn('How has work been recently?', response.json()['responses'])
    
    # This function tests the Rasa_trigger_function which is to used to trigger the conversation flow when the webpage is loaded
    def test_conversation_start_via_trigger_function(self, mock_post):
        # Sets up session data for testing, specifically the user ID that is to be passed
        session = self.client.session
        session['username'] = 'user_27362781'
        session.save()

        # Simulates a question that Rasa is to utter when the webpage loads that is sent back as a response
        mock_post.return_value.json.return_value = {"responses": ["How was your day today?"]}

        response = self.client.post('/trigger_rasa_rule/', {'intent': 'open'}, content_type='application/json')

        # Checks user ID is in the session, the status code is 200, the response length is 1 and that the response is the same as expected.
        self.assertIn('username', self.client.session)
        self.assertEqual(response.status_code, 200)
        self.assertEqual(len(response.json()), 1)
        self.assertIn('How was your day today?', response.json()['responses'])
