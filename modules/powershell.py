import logging
import subprocess
import modules.sql as sql
from datetime import datetime, timedelta

def create_employee(employee_list): #Return the CN name of the newly created AD account. 
    #local variables
    var_list =[]
    default_ad_groups = ['All - Users',
                        'Domain Web Users', 'ITS AD Access - None',
                        'MFA - Included', 'Microsoft A5 - Student']
    working_ou = 'OU=Volunteers,OU=Logon Accounts,OU=Trevecca Nazarene University,DC=trevecca,DC=int'

    pid = employee_list[0]
    firstName = employee_list[1]
    lastName = employee_list[3]
    middleName = [employee_list[2]]
    if middleName[0] != '': 
        middleInital = middleName[0][0]
        fullname = f"{lastName}, {firstName} {middleInital}" 
        employee_identity = f"CN={lastName}\, {firstName} {middleInital},{working_ou}"
    else:
       middleInital=''
       fullname = f"{lastName}, {firstName}" 
       employee_identity = f"CN={lastName}\, {firstName},{working_ou}"
      # middleInital = 'Ander Wcohe'
    username = employee_list[4] #+ '_test'
    dob = employee_list[5]
    ssn4 = employee_list[6]
    password = employee_list[7]

    ou = f'-Path "{working_ou}"'
    identity = f"-name '{fullname}'"
    samAccount = f"-SamAccountName '{username}'"
    
    expiration_date = datetime.now()  + timedelta(15)
    expiration_date =expiration_date.strftime("%m/%d/%Y")

    
    #Populate the array variables used in the script. Fullname, Firstname, MiddleInital, Last_Name, {mail/userPrincipalName}, microsoft_mail, proxy_address, dob, pid, ssn4
    var_list.append(['fullname', 256, fullname]) 
    var_list.append(['firstName', 64, firstName])
    var_list.append(['MiddleInital', 6, middleInital])
    var_list.append(['lastName', 64, lastName])
    var_list.append(['email', 256, username + '@trevecca.edu'])
    var_list.append(['ms_smtp_email', 1123, f'SMTP:{username}@trevecca.mail.onmicrosoft.com'])
    var_list.append(['proxy_smtp_email', 1123, f'SMTP:{username}@trevecca.edu'])
    var_list.append(['dob',64,username + '@trevecca.edu']) 
    var_list.append(['pid',64,pid])
    var_list.append(['ssn4',64,ssn4]) 

    #Validate the fields throws an exception if it fails.
    validate_variables(var_list)

    #AD Attribute Variables
    att_DisplayName = f"'displayName'= \"{fullname}\""
    att_givenName = f"'givenName'=\"{firstName}\""
    if len(middleName[0]) > 0:
        att_initials = f"'initials'=\"{middleInital}\""
    else: 
        att_initials = ''
    att_mail = f"'mail'=\"{username}@trevecca.edu\""
    att_targetAddress = f"'targetAddress'=\"SMTP:{username}@trevecca.mail.onmicrosoft.com\""
    att_sn = f"'sn'=\"{lastName}\""
    att_treveccaBDay = f"'treveccaBDay'=\"{dob}\""
    att_treveccaPID = f"'treveccaPID'=\"{pid}\""
    att_treveccaSSN4 = f"'treveccaSSN4'=\"{ssn4}\""
    att_proxyAddresses = f"'proxyAddresses'=\"SMTP:{username}@trevecca.edu\""
    att_userPrincipalName = f"'userPrincipalName'=\"{username}@trevecca.edu\""
    other_Att = f'-OtherAttributes @{{{att_DisplayName};{att_givenName};{att_targetAddress};{att_initials};{att_mail};{att_proxyAddresses};{att_sn};{att_treveccaBDay};{att_treveccaPID};{att_treveccaSSN4};{att_userPrincipalName}}}'
    AccountPassword = f'-AccountPassword (ConvertTo-SecureString -AsPlainText "Welcome{password}" -Force)'
    
    AccountExpirationDate = f'-AccountExpirationDate {expiration_date}'

    #Create the New User
    Script = f'New-ADUser {identity} {ou} {samAccount} {other_Att} {AccountPassword} {AccountExpirationDate}'  #{PasswordNeverExpires}' 
    run_script(Script)
    logging.info(f'Created User: {username}')

    #Add the second proxy email address to the account
    Script = f'Set-ADUser \'{employee_identity}\' -Add @{{ProxyAddresses="smtp:{username}@trevecca.mail.onmicrosoft.com"}}'
    run_script(Script)

    for group in default_ad_groups:
        add_group(group, employee_identity)
    return(employee_identity)


def enable_account(id):
    Script = f"Enable-ADAccount -Identity '{id}'"
    run_script(Script)
    logging.info(f'Account has been enabled')

def delete_account(id):
    Script = f"Remove-ADUser -Identity '{id}' -Confirm:$False"
    run_script(Script)
    logging.warning(f'User {id} was deleted')
def add_group(group,id):
    Script = f"Add-ADGroupMember -Identity '{group}' -Members '{id}'"
    run_script(Script)
    logging.info(f'Added to AD Group {group}')
def run_script(script):
    ps_result =subprocess.run(["powershell.exe",script],capture_output=True, text=True)
    output = ps_result.stdout
    output = output.replace('\n','')
    error_output =  ps_result.stderr
    error_output =  error_output.replace('\n','')
    
    if error_output != '' :
        raise Exception (error_output)
        #logging.warning(error_output)
    return output
def validate_variables(list): #Validates all the variables in the provided array. Throws an error if fails.
    for record in list:
        if len(record[2]) > record[1]:
            #logging.error(f'{record[0]} is bad.')
            raise Exception(f'{record[0]} is bad.')
    logging.info('All fields have been validated.')

def account_exist(id, username):
    username_status = False
    id_status = False
    Script = f"Get-ADUser -Filter{{SamAccountName -eq '{username}'}}"
    user_name_results = run_script(Script)
    Script = f"Get-ADUser -Filter{{treveccapid -eq '{id}'}}"
    pid_results = run_script(Script)

    if pid_results != '':
        logging.warning('Id already in use. Creating account anyways.')

    if user_name_results != '':
        logging.error('Username already in use in AD. Skipping record.')
        raise Exception(f'Username ({username}) already in use in AD.')
    
    if pid_results == '' and user_name_results =='':
        logging.info('No Conflicts detected with Account_Exist function')
    

    print(id_status, username_status)

def username_exist(id, username):
    records = sql.stored_procedure(f"ad.dbo.Check_Username '{username}'")
    if records != None:
        if records[0][0] != id:
            logging.error('Username already taken')
            raise Exception(f'Username ({username}) already taken.')
    logging.info('Username is available')
