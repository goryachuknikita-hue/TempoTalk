from django.apps import AppConfig
#from transformers import AutoTokenizer, AutoModelWithLMHead

class ChatbotConfig(AppConfig):
    default_auto_field = 'django.db.models.BigAutoField'
    name = 'chatbot'

    '''
    def ready(self):
        global tokenizer
        global model
        model = AutoModelWithLMHead.from_pretrained("mrm8488/t5-base-finetuned-emotion")
        tokenizer = AutoTokenizer.from_pretrained("mrm8488/t5-base-finetuned-emotion")
        print("the model has been imported successfully")
    '''