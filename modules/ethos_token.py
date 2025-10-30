import os
from datetime import datetime, timedelta
from  requests import request
import modules.sql as sql

# token = None
# GLOBAL_API_KEY = environ['api_key']
# GLOBAL_APP_NAME = environ['app_name']

class APITokenError(Exception):
    def __init__(self, message):
        super().__init__(message)

class ApiToken:
    """
    Represents an API token with an associated ID and expiration time.

    Attributes:
        id (str): The ID of the API token.
        expire (datetime): The expiration time of the API token.
    """
    def __init__(self, token_id: str = None, token_expire: datetime = None):
        if token_id is None:
            self.new_token()
        else:
            self.id = token_id
            self.expire = token_expire

    def new_token(self):
        headers = {
        'Authorization': 'Bearer ' + os.getenv('api_key')
        }
        token_url = 'https://integrate.elluciancloud.com/auth'
        ethos_token_expire = 300
        response = request("POST", token_url, headers=headers)
        if 200 <=  response.status_code < 300:
            self.id = response.text
            self.expire = datetime.now() + timedelta(seconds=ethos_token_expire)
        else:
            raise APITokenError(f"Failed to retrieve API token. Status code: {response.status_code}")