import os
import modules.sql as sql

from json import loads
from  requests import request
import subprocess
from datetime import datetime, date
import logging
from pathlib import Path

from modules.ethos_token import ApiToken

ETHOS_URL = 'https://integrate.elluciancloud.com/'
API_URL  =  ETHOS_URL + 'api/'

class NonEmployee:
    def __init__(self, employee_id = None, person_guid  = None,
                 First_name  = None,  Middle_name  = None, Last_name  = None,
                 dob = None, dob_pass = None, SSN4  = None, Username  = None,
                 dept = None, position = None, dept_number = None,
                 AD_Status =None, classification = None, classification_title = None):
        self.id = employee_id
        self.person_guid = person_guid
        self.First_name = First_name
        self.Middle_name = Middle_name
        self.Last_name = Last_name
        self.dob = dob
        self.dob_pass = dob_pass
        self.SSN4 = SSN4
        self.Username = Username
        self.position = position
        self.dept = dept
        self.dept_number = dept_number
        self.classification = classification 
        self.classification_title = classification_title
        self.AD_Status = AD_Status

def process_non_employee_record(id) -> None:
        if len(id) == 7:
                User = NonEmployee(employee_id=id) #create an instance of the employee class 
        else:
                raise Exception(f"ID {id} isn't a valid colleague id.")
        
        get_non_employee_data(User)
        log_print(User.First_name + ' ' + User.Last_name)

        #Check if AD account exists.
        if User.AD_Status == True:
                #Skip record
                log_print('Account Already Exists')
        else:
                #Export Record to SQL.
                log_print('Exporting Record')
                user_record = (f"{User.id},{User.First_name},{User.Middle_name},"
                                f"{User.Last_name},{User.Username},{User.dob},{User.SSN4},"
                                f"{User.SSN4}{User.dob_pass}")
                sql.sql_record(User.id,user_record)

def api_request_get(headers, endpoint):
    """Retrieves data from ethos. Returns either an status code or the json data based on the status code."""

    response = request("GET", endpoint, headers=headers)
    status = response.status_code
    if 200 <= status < 300:    
        json_data = loads(response.text)
        return(json_data)
    else:
        raise Exception(f"api_request_get failed to get results. Status: {status}")

def get_personal_data(token, nemp_obj: NonEmployee):
    """Get user data from the person end point. Uses an instance of the employee class"""
    #This code only works if the employee instance has either a person guid or the employee id. 
    if nemp_obj.person_guid is not None:
        endpoint = API_URL + f'persons/{nemp_obj.person_guid}'
    elif nemp_obj.id is not None:        
        endpoint = API_URL + f'persons?criteria={{"credentials":[{{"type":"colleaguePersonId","value":"{nemp_obj.id}"}}]}}'
    headers = {'Authorization': f'Bearer {token.id}'}
    results = api_request_get(headers, endpoint)

    if type(results) == list: #if you provide the id number then your results should be a list even if you only get one result back. 
        results = results[0]
        nemp_obj.person_guid = results['id']


    dob = results.get('dateOfBirth')  #Get DOB if exist
    nemp_obj.dob = dob
    dob =  datetime.strptime(dob, '%Y-%m-%d')
    nemp_obj.dob_pass =dob.strftime("%m%d%Y")
    for cred in results['credentials']: #Get id, username, and last four of ssn.
        if cred['type'] == 'colleaguePersonId':
            nemp_obj.id = cred['value']   #This code is possibly redundent if you already have the id number. I left the code as is just to not over complicate it. 
        if cred['type'] == 'taxIdentificationNumber':
            nemp_obj.SSN4 = cred['value'][-4:]
        if cred['type'] == 'colleagueUserName':
            nemp_obj.Username = cred['value']
    
    if type(results['names']) == list: #Get the prefered name. 
        if 'names' in results:
                for name in results['names']:
                    if 'preference' in name:
                        nemp_obj.First_name = name['firstName']
                        nemp_obj.Last_name = name['lastName']
                        nemp_obj.Middle_name = name.get('middleName', '')

def check_ad_account_exists(username):
    email = username + '@trevecca.edu'
    ps_result =subprocess.run(["powershell.exe",f"Get-ADUser -filter {{userPrincipalName -eq '{email}'}} | select name | ft -HideTableHeaders "],capture_output=True, text=True)
    output = ps_result.stdout
    output = output.replace('\n','')
    if output == '':
        return(False)
    else:
        return(True)
    
def get_non_employee_data(emp_obj: NonEmployee):
    ethos_token = ApiToken()
    get_personal_data(ethos_token, emp_obj)
    if emp_obj.Username is not None:
        emp_obj.AD_Status = check_ad_account_exists(emp_obj.Username)

def enable_logging(filename=os.path.basename(__file__), dir = Path(__file__).resolve().parent,  LogLevel=10, Logmode='a' ):
        filename = f"{filename}_{str(date.today())}.log"
        file = dir.joinpath(filename)
        logging.basicConfig(
        filename= file,
        #encoding='utf-8', 
        level=LogLevel, 
        format='%(asctime)s %(levelname)s:\t%(message)s',
        filemode= Logmode ,
        datefmt='%m/%d/%Y %I:%M:%S %p')
        console = logging.StreamHandler()
        console.setLevel(logging.INFO)

def log_print(message: str)->None:
        """
        Takes a string a prints the message to the console as well as to the logs.
        
        Args:
                message(str) The message to be sent to logging and console.
        """
        print(message)
        logging.info(message)

