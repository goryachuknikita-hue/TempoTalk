# This files contains your custom actions which can be used to run
# custom Python code.
#
# See this guide on how to implement these action:
# https://rasa.com/docs/rasa/custom-actions

from rasa_sdk import Action
from rasa_sdk.events import SlotSet
import random

class ActionAskRandomQuestions(Action):
    def name(self):
        return "action_ask_random_questions"

    def run(self, dispatcher, tracker, domain):
        questions = [
            "What is your favorite color?",
            "What is your hobby?",
            "What is your favorite food?",
            "Where are you from?",
            "What is your favorite movie?"
            # Add more questions as needed
        ]

        selected_questions = random.sample(questions, 3)

        for question in selected_questions:
            dispatcher.utter_message(text=question)

        return []



'''
class ActionCustomSessionStart(Action):
    def name(self) -> str:
        return "action_custom_session_start"

    async def run(self, dispatcher: CollectingDispatcher, tracker, domain) -> List[EventType]:
        # Any other things you want to initialize based on session start
        dispatcher.utter_message(text="Hello! How are you feeling today?")

        # Return an empty list of events since we've already sent the messages
        return [SessionStarted()]
'''