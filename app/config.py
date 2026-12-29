import os

def get_model():
   model_name = os.getenv("OPENAI_MODEL", " ").strip()
   
   if model_name:
       return model_name
   else:
       return "gpt-6-luna"