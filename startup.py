from mysql.connector import connect
from fastapi import FastAPI
from fastapi import Request

app=FastAPI()

@app.put('/insert_data')
#This is a decorator that tells FastAPI to map the function insert_data to a specific API endpoint.
#/insert_data: This is the URL path for the endpoint.
#put: This specifies that the HTTP method used to access this endpoint is PUT
async def insert_data(request:Request):
    #Defines an asynchronous function named insert_data.
    #The function takes one argument, request, which is an instance of the Request class.
    #This object contains all the information about the incoming HTTP request
    _connection = connect(user='OmLaxmi',
                      password='OmShakti786',
                      host='localhost',
                      database='EmployeeStorage')
    #connect(...): Establishes a connection to the MySQL database using the provided cred's
    #host='localhost': The location of the database server (on the same machine).
    _cursor = _connection.cursor()
    #_cursor = _connection.cursor(): Creates a cursor object from the connection.
    #The cursor is used to execute SQL queries against the database.
    _data =await request.json()
    #This line asynchronously reads the body of the incoming HTTP request and parses it as JSON.
    #The resulting Python object (expected to be a list of employee dictionaries)
    #is stored in the _data variable
    query_one =\
    """
    CREATE TABLE IF NOT EXISTS employees_final (
    _id INT,
    name VARCHAR(100),
    age INT,
    department VARCHAR(100));"""
    #IF NOT EXISTS: This clause ensures the table is only created if it doesn't already exist,
    #preventing an error if the function is called multiple times
    _cursor.execute(query_one)

    for emp in _data:
    #for emp in _data:: The code iterates through each item (emp) in the _data list (each
    #item is expected to be a dictionary representing an employee).
        query_two = \
        '''
        INSERT INTO employees_final(_id,name,age,department)
        Values (%s,%s,%s,%s);
        '''
        #Values (%s,%s,%s,%s): The %s placeholders are used instead of directly inserting the values into
        #the string.This is the preferred and safer way to handle variables in SQL queries, 
        #as it helps prevent SQL Injection attacks.
        _cursor.execute(query_two,
                        (emp['_id'],emp['name'],emp['age'],emp['department']))
        #The second argument emp['_id']...., a tuple containing the employee data, is safely 
        #substituted for the %s placeholders.
        _connection.commit()
        #This is a crucial step that persists the changes made by the INSERT query to the database.
        #Without commit(), the data would not be saved permanently.
    _cursor.close()
    _connection.close()
    return 'success'

@app.get('/get_data/{_id}')#This is a decorator that registers the function get_data as an API route.
#get: Specifies that the HTTP method is GET, which is the standard method for retrieving data
# get_data or get-data can also be given
# if you provide the above line in this way @app.get('/get_data'[id]) it throws an error
#TypeError: string indices must be integers, not 'builtin_function_or_method'
#/get_data/{_id}: Defines the URL path. The {_id} part is a path parameter
#It tells FastAPI to capture the value placed in this segment of the URL and pass it to the
#function as the argument named _id. For example, accessing /get_data/101 would
#set the value of _id to 101.
def get_data(_id):#It takes one argument, _id, which receives the value from the URL path
    _connection = connect(user='OmLaxmi',
                      password='OmShakti786',
                      host='localhost',
                      database='EmployeeStorage') # need to this DB in MySQL
    _cursor =_connection.cursor()
    # Creates a cursor object. This object is the interface used to send 
    # SQL commands and fetch results from the database
    query_one =\
    f""" 
    SELECT *FROM employees_final WHERE _id ={_id} 
    """
    #_id value passed into the function (from the URL), which takes it from postman
    #Defines the SQL query using an f-string (indicated by the f before the opening quote).
    #Note on Security: While functional, using f-strings to directly insert variables into SQL queries
    #is generally unsafe and makes the code vulnerable to SQL Injection attacks. 
    #The best practice is to use placeholders (e.g., WHERE _id = %s) and pass 
    #the variable as a separate argument to _cursor.execute().
    _cursor.execute(query_one)
    _data=list(_cursor)
    #_data is expected to contain either a list with one tuple (the employee data) or an empty list.
    _cursor.close() # Closes the cursor object, freeing its associated resources.
    _connection.close()
    #Closes the database connection, which is essential to release the resource back to the server.
    if _data:
        return _data
    #sends the list of employee data (likely a list containing a single tuple)
    #back to the client as a JSON response
    else:
        return{'message': 'No data found'}
    #sends a dictionary with a message indicating the data was not found. 
    #This will also be returned to the client as a JSON response

@app.post('/update_data')   
async def update_data(request:Request):
#Defines the function as asynchronous (async def) and expects the 
#incoming request details in the request parameter
    print('entered +++++++++++')
    _connection = connect(user='OmLaxmi',
                      password='OmShakti786',
                      host='localhost',
                      database='EmployeeStorage')
    _cursor = _connection.cursor()
    _data = await request.json()
    #Asynchronously reads and parses the JSON body of the incoming HTTP request. 
    #This JSON is expected to be a dictionary containing the employee's _id and the new department value.
    print('data ---> ', _data)
    query_one =\
    """
    UPDATE employees_final SET department="%s" WHERE _id="%d";
    """ % (_data['department'], _data['_id'])
    # This defines the SQL UPDATE statement using C-style string formatting (%s and %d).
    # The values are substituted into the placeholders: %s is replaced by the department string, 
    # and %d is replaced by the integer ID
    # if the query is given as UPDATE employees_final SET department={'department'} WHERE _id={'_id'};
    # Throws an error Unknown column 'IT' in 'field list'
    _cursor.execute(query_one)
    _cursor.close()
    _connection.close()

    if _data:
        return _data
    else:
        return{'message': 'No data is updated'}
    
@app.delete('/delete_data/{_id}')
def delete_data(_id):
    _connection = connect(user='OmLaxmi',
                      password='OmShakti786',
                      host='localhost',
                      database='EmployeeStorage') # need to this DB in MySQL
    _cursor =_connection.cursor()
    query_one =\
    f"""
    DELETE FROM employees_final WHERE _id = {_id} 
    """
    _cursor.execute(query_one)
    _connection.commit()
    rows_affected = _cursor.rowcount
    #After an INSERT, UPDATE, or DELETE command is executed, the mysql.connector cursor object has 
    #a property called rowcount which holds the number of rows that were changed (deleted in this case).
    print('rows affected---->', rows_affected)
    _cursor.close()
    _connection.close()
    if rows_affected > 0:
        return {'message': f'Employee with ID {_id} successfully deleted.'}
    else:
        return {'message': f'No employee found with ID {_id}. Deletion failed.'}

if __name__ == '__main__':
#This standard Python block ensures the code inside only runs when the script is executed directly 
# (e.g., python script.py),not when it's imported as a module elsewhere.
    app.run(host='localhost',
#app.run(...): This line starts the development server (likely a Flask server, as this is the 
# standard Flask syntax,although FastAPI usually uses Uvicorn).
#host='localhost': Makes the API accessible only from the computer it's running on.
            port=8000,
#port=8000: Specifies the port number the server listens on (e.g., http://localhost:8000).
            debug=True)
#debug=True: Enables automatic code reloading on save and provides a debugger for easier development.