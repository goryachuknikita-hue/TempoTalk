import psycopg2
from psycopg2 import sql

# https://www.geeksforgeeks.org/do-loop-in-postgresql-using-psycopg2-python/
songs = [
    ('Flume', 'Bon Iver'),
    ('Real Death', 'Mount Eerie'),
    ('Give Up the Ghost', 'Radiohead'),
    ('A.P.I.D.T.A', 'Jay Electronica'),
    ('Out of Time', 'Blur'),
    ('Poreclain', 'Red Hot Chili Peppers'),
    ('These Days', 'Nico'),
    ('Faucet', 'Earl Sweatshirt'),
    ('White Horse', 'Taylor Swift'),
    ('Angeles', 'Elliot Smith')
]

mood_id = 2

# Connect to the database
connection = psycopg2.connect(
    dbname="music_mood_db", 
    user="postgres", 
    password="nikoctosuperuser", 
    host="localhost", 
    port="5432"
)

cur = connection.cursor()

# Iterate over the list of songs and insert each into the database
for title, artist in songs:
    cur.execute(
        sql.SQL("INSERT INTO Songs (title, artist) VALUES (%s, %s) RETURNING id;"),
        (title, artist)
    )
    song_id = cur.fetchone()[0]

    cur.execute(
        sql.SQL("INSERT INTO moodsong (song_id, mood_id) VALUES (%s, %s);"),
        (song_id, mood_id)
    )

    connection.commit()

cur.close()
connection.close()

print(f"{len(songs)} songs inserted successfully.")