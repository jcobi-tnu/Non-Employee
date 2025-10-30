
from pathlib import Path
from dotenv import load_dotenv

env_file = Path(__file__).resolve().parent.joinpath('.env')
load_dotenv(env_file)


from modules.general import enable_logging, log_print, process_non_employee_record
from modules.sql import stored_procedure, sql_query
from modules.powershell import create_employee, enable_account

#import ac_email as ac_e

def main():
        user_id = input('Enter the non employee id number: ')
        Dir = Path(__file__).parent
        LogDir = Dir.joinpath("log")
        enable_logging(dir = LogDir, filename=Dir.name, LogLevel=20)
        if user_id != '':
                process_non_employee_record(id = user_id)

        stored_procedure('Account_Creation_Non_Employee_AD_SYNC_CREATE_RECORD')
        sql_data = sql_query("select record from Account_Creation_Non_Employee_Create_Record where date_created is null")
        if len(sql_data) > 0:
                for account in sql_data:
                        employee_list = account[0].split(",")
                        log_print(f'Creating AD account for {employee_list[1]} {employee_list[3]}')
                        dn_account = create_employee(employee_list)
                        log_print('Record Created')
                        enable_account(dn_account)
                        log_print('Record Enabled')
                stored_procedure('Account_Creation_Non_Employee_AD_SYNC_CREATE_RECORD')


if __name__ == '__main__':
        main()
        # try:
        #         main()
        # except Exception as err:
        #         var = traceback.format_exc()
        #         ac_e.TNU_EMAIL(message=f"Non_Employee Account Creation Failed. {err=}, {type(err)=}\n{var}")
        #         logging.error(f"{err}\n{type(err)=}\n{var}")
        #         log_print("Job didn't finish correctly.")