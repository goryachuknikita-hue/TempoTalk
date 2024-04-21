from django.db import models

# These are Classes and models for out Postgress Database.
# We set it so that Django doesn't manage the database and its entiries since we were managing within postgres.
# This is set in class Meta.

class Mood(models.Model):
    name = models.CharField(max_length=255)

    class Meta:
        managed = False
        db_table = 'mood'

    def __str__(self):
        return self.name
    
class Songs(models.Model):
    title = models.CharField(max_length=255)
    artist = models.CharField(max_length=255)

    class Meta:
        managed = False
        db_table = 'songs'

    def __str__(self):
        return f"{self.title} by {self.artist}"

class MoodSong(models.Model):
    song = models.ForeignKey(Songs, on_delete=models.CASCADE)
    mood = models.ForeignKey(Mood, on_delete=models.CASCADE)

    class Meta:
        managed = False
        db_table = 'moodsong'