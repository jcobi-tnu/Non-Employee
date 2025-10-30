import pyodbc
import os

CONN_STR = f"DRIVER={{SQL Server}};SERVER={os.getenv('server')};DATABASE={os.getenv('db')};Trusted_Connection=yes;"

import pyodbc
import os

CONN_STR = f"DRIVER={{SQL Server}};SERVER={os.getenv('server')};DATABASE={os.getenv('db')};Trusted_Connection=yes;"

def sql_record(id, record):
    query = f"IF NOT EXISTS(select *from Account_Creation_Non_Employee_Create_Record where record = '{record}') begin INSERT INTO Account_Creation_Non_Employee_Create_Record(ID, record) Select '{id}','{record}' end "
    insert_query(query)



def insert_query(query, params=None):
    try:
        with pyodbc.connect(CONN_STR, autocommit=True) as conn:
            with conn.cursor() as cursor:
                if params:
                    cursor.execute(query, params)
                else:
                    cursor.execute(query)
    except Exception as e:
        raise Exception(f"ConnectionString: {CONN_STR}\nError Message: {e}")


def sql_query(query, params=None):
    try:
        with pyodbc.connect(CONN_STR, autocommit=True) as conn:
            with conn.cursor() as cursor:
                if params:
                    cursor.execute(query, params)
                else:
                    cursor.execute(query)
                rows = cursor.fetchall()
                return rows if rows else None
    except Exception as e:
        raise Exception(f"ConnectionString: {CONN_STR}\nError Message: {e}")


def stored_procedure(query):
    try:
        with pyodbc.connect(CONN_STR, autocommit=True) as conn:
            with conn.cursor() as cursor:
                cursor.execute(query)
    except Exception as e:
        raise Exception(f"ConnectionString: {CONN_STR}\nError Message: {e}")


def insert_query(query):
    try:
        with pyodbc.connect(CONN_STR, autocommit=True) as conn:
            with conn.cursor() as cursor:
                cursor.execute(query)
    except Exception as e:
        raise Exception (f"ConnecitonString: {CONN_STR}\nError Message: {e}")
    
def sql_query(query):
    try:
        with pyodbc.connect(CONN_STR, autocommit=True) as conn:
            with conn.cursor() as cursor:
                cursor.execute(query)
                row = cursor.fetchall()
                if row == None:
                    return None 
                else:
                    return row
    except Exception as e:
        raise Exception (f"ConnecitonString: {CONN_STR}\nError Message: {e}")

def stored_procedure(query):
    try:
        with pyodbc.connect(CONN_STR, autocommit=True) as conn:
            with conn.cursor() as cursor:
                cursor.execute(query)
    except Exception as e:
        raise Exception (f"ConnecitonString: {CONN_STR}\nError Message: {e}")
    