import unittest
from unittest.mock import Mock 
from actions.actions import ActionAskRandomQuestion

# These links and webpages were used for helping write the unit tests below and help understand Actions and Events.
# https://rasa.com/docs/rasa/action-server/events/
# https://rasa.com/docs/rasa/custom-actions
# https://rasa.com/docs/action-server/sdk-tracker/
# https://pytest-with-eric.com/mocking/pytest-mock-multiple-return-values/
# https://stackoverflow.com/questions/59199338/rasa-getting-slot-value-for-use-in-custom-action
# https://kapeli.com/cheat_sheets/Python_unittest_Assertions.docset/Contents/Resources/Documents/index

class TestActionAskRandomQuestions(unittest.TestCase):

    def setUp(self):
        # This setup will run before each test
        self.action = ActionAskRandomQuestion()
        self.dispatcher = Mock()
        self.domain = {}
        self.tracker = Mock()

    def test_ask_first_question(self):
        # Return None when the `get_slot method is called with 'asked_questions'. 
        # This simulates the scenario where no questions have been asked yet.
        self.tracker.get_slot.return_value = None
        events = self.action.run(self.dispatcher, self.tracker, self.domain)
        # We check that `utter_message` was called exactly once on the dispatcher
        self.dispatcher.utter_message.assert_called_once()

        # Find the SlotSet event for 'asked_questions by looping loop through the list of events returned by the action'
        asked_questions_slot = None
        for event in events:
            if event.get('event') == 'slot' and event.get('name') == 'asked_questions':
                asked_questions_slot = event
                break
        
        # Assert that the event was found, so the slot was set 
        self.assertIsNotNone(asked_questions_slot)
        #  We assert that the length of the 'value' list in our `SlotSet` event is 1, meaning 1 questions was asked
        self.assertEqual(len(asked_questions_slot.get("value")), 1)

    def test_ask_subsequent_question(self):
        # Simulate that one question has already been asked by returning a list with one question
        self.tracker.get_slot.return_value = ["What is the first thing you do in the morning?"]
        events = self.action.run(self.dispatcher, self.tracker, self.domain)
        self.dispatcher.utter_message.assert_called_once()
    
        # Find the SlotSet event for 'asked_questions by looping loop through the list of events returned by the action'
        asked_questions_slot = None
        for event in events:
            if event.get('event') == 'slot' and event.get('name') == 'asked_questions':
                asked_questions_slot = event
                break

        self.assertIsNotNone(asked_questions_slot)
        # Assert that the length of the slot in the SlotSet event is 2, meaning 2 questions have been asked.
        self.assertEqual(len(asked_questions_slot.get("value")), 2)

    def test_no_repeated_questions(self):
        # Simulate two questions have already been asked
        self.tracker.get_slot.return_value = [
            "What is the first thing you do in the morning?",
            "What do you usually like to do while listening to music?"
        ]

        events = self.action.run(self.dispatcher, self.tracker, self.domain)

        # Find the SlotSet event for 'asked_questions by looping loop through the list of events returned by the action'
        asked_questions_slot = None
        for event in events:
            if event.get('event') == 'slot' and event.get('name') == 'asked_questions':
                asked_questions_slot = event
                break
        
        # Verify the dispatcher was called with a text argument and retrieve that text value
        args, kwargs = self.dispatcher.utter_message.call_args
        asked_question = kwargs.get('text', '')
        # Verify the question was appended to the list
        self.assertEqual(len(asked_questions_slot.get("value")), 3)
        # Assert that the asked question was not in the asked_questions slot
        self.assertNotIn(asked_question, asked_questions_slot, "A repeated question was asked.")
    
    def test_completion_message(self):
        # Simulate that all questions have been asked
        asked_questions = [
            "What is the first thing you do in the morning?",
            "What do you usually like to do while listening to music?",
            "What’s the most spontaneous thing you’ve done lately?"
        ]

        self.tracker.get_slot.return_value = asked_questions
        events = self.action.run(self.dispatcher, self.tracker, self.domain)

        # Find the SlotSet event for 'asked_questions by looping loop through the list of events returned by the action'
        asked_questions_slot = None
        for event in events:
            if event.get('event') == 'slot' and event.get('name') == 'asked_questions':
                asked_questions_slot = event
                break

        # Assert that the below text was called, which should happen after the 3 questions have been asked 
        self.dispatcher.utter_message.assert_called_with(text="That's all for the random questions. Thank you!")
        # Assert the asked_questions slot is reset since all questions have been asked
        self.assertEqual(len(asked_questions_slot.get("value")), 0)

if __name__ == '__main__':
    unittest.main()