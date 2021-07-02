import requests
from conf import *

def update_model():
    res = requests.get(API_MODEL + "getModel")
    open("saved_model.pb", 'wb').write(res.content)
    pass