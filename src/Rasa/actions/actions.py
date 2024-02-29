# This files contains your custom actions which can be used to run
# custom Python code.
#
# See this guide on how to implement these action:
# https://rasa.com/docs/rasa/custom-actions


from rasa_sdk import Action
from rasa_sdk.events import SlotSet
import random

class ActionAskRandomQuestion(Action):

    def name(self):
        return "action_ask_random_questions"

    def run(self, dispatcher, tracker, domain):
        questions = {
            "How was your day today?": "inform_first_answer",
            "What is the first thing you do in the morning?": "inform_second_answer",
            "What do you usually like to do while listening to music?":"inform_third_answer",
            "What’s the most spontaneous thing you’ve done lately?":"inform_fourth_answer",
            "How has work been recently?": "inform_fifth_answer"
        }

        asked_questions = tracker.get_slot('asked_questions') or []

        available_questions = {q: i for q, i in questions.items() if q not in asked_questions}

        if len(asked_questions) < 3:  # If less than 3 questions have been asked
            question, intent = random.choice(list(available_questions.items()))
            # Ask the next question
            dispatcher.utter_message(text=question)
             # Update the list of asked questions
            asked_questions.append(question)
            # Set the slots with the updated list and the next expected intent
            return [SlotSet("asked_questions", asked_questions)]
        else:
            # If 3 questions have already been asked
            dispatcher.utter_message(text="That's all for the random questions. Thank you!")
            return [SlotSet("asked_questions", [])]  # Reset the asked_questions slot
            