# This files contains your custom actions which can be used to run
# custom Python code.
#
# See this guide on how to implement these action:
# https://rasa.com/docs/rasa/custom-actions


from rasa_sdk import Action
from rasa_sdk.events import SlotSet
import random

# this class contains handles the receiving and sending of questions to the frontend of the chatbot
class ActionAskRandomQuestion(Action):
    # all 20 questions are contained into this array
    questions = {
        "What is the first thing you do in the morning?": "inform_answer",
        "What do you usually like to do while listening to music?":"inform_answer",
        "What’s the most spontaneous thing you’ve done lately?":"inform_answer",
        "How has work been recently?": "inform_answer",
        "What habit do you have that you think not many other people have?": "inform_answer",
        "If there was a slogan for your life, what would it be?": "inform_answer",
        "What’s something that’s been on your mind lately?": "inform_answer",
        "What is something new you tried recently and how did you feel about it?": "inform_answer",
        "How do you deal with situations that are out of your control?": "inform_answer",
        "What are your opinions on the rise of AI?": "inform_answer",
        "What do you think is the meaning of life?": "inform_answer",
        "Is it hard for you to accept feedback?": "inform_answer",
        "What are your thoughts on social media?": "inform_answer",
        "What is one thing you would tell your younger self?": "inform_answer",
        "How do you feel about modern cinema?": "inform_answer",
        "How did you sleep last night?": "inform_answer",
        "Has a book/movie left a lasting impression on you? What was the impression?": "inform_answer",
        "What is an unpopular opinion you hold onto?": "inform_answer",
        "How would you describe your mood for the past week?": "inform_answer"
    }


    # function returns the ask_random_questions action as described in the rules
    def name(self):
        return "action_ask_random_questions"

    def run(self, dispatcher, tracker, domain):
  
        # tracker which holds the asked questions for the purpose of preventing questions from being asked twice per session
        asked_questions = tracker.get_slot('asked_questions') or []

        available_questions = {q: i for q, i in ActionAskRandomQuestion.questions.items() if q not in asked_questions}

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
            