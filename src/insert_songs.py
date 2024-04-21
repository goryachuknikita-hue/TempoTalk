import psycopg2
from psycopg2 import sql

# This file was used to populate the data base, specifically the Songs table and the MoodSongs table.

# https://www.geeksforgeeks.org/do-loop-in-postgresql-using-psycopg2-python/
songs = [
    ('Surprise Surprise', 'Sweet Bird of Paradox'),
    ('Sister Surprise', 'Gary Numan'),
    ('Welcome to Paradise', 'Green Day'),
    ('The Element of Surprise', 'E-40'),
    ('What a Surprise', 'The Pointer Sisters'),
    (r"It's Oh So Quiet", 'Bjork'),
    ('It Was A Good Day', 'Ice Cube'),
    ('In the Air Tonight', 'Phil Collins'),
    ('Stairway to Heaven', 'Led Zeppelin'),
    ('The Rite of Spring', 'Igor Stravinsky')
]

mood_id = 6

# Connect to the database
connection = psycopg2.connect(
    dbname="music_mood_db", 
    user="postgres", 
    password="nikoctosuperuser", 
    host="localhost", 
    port="5432"
)

# Create a cursor
cur = connection.cursor()

# Iterate over the list of songs and insert each into the tables row by row
for title, artist in songs:
    cur.execute(
        sql.SQL("INSERT INTO Songs (title, artist) VALUES (%s, %s) RETURNING id;"),
        (title, artist)
    )
    # get the unique song id that was just created for the inserted song
    song_id = cur.fetchone()[0]

    # populate the MoodSong table linking the songs id to the mood id
    cur.execute(
        sql.SQL("INSERT INTO moodsong (song_id, mood_id) VALUES (%s, %s);"),
        (song_id, mood_id)
    )

    connection.commit()

cur.close()
connection.close()

print(f"{len(songs)} songs inserted successfully.")
