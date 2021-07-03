import requests
from conf import *

# Call To API to get last model trained
def update_model():
    res = requests.get(API_MODEL + "getModel")
    open("saved_model.pb", 'wb').write(res.content)
    pass