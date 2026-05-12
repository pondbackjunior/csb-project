# Polls app

This is a version of the [Django](https://www.djangoproject.com/) project's [tutorial](https://docs.djangoproject.com/en/2.1/intro/tutorial01/) `polls` app.

The app contains functionality to vote in polls, create and edit them, and log in as users.

# Installation

Clone the project, then navigate to the project directory:
```
 cd csb-project
```

Create a virtual environment:
```
 python3 -m venv venv
```

Activate the virtual environment, depending on OS:

Windows:
```
 venv\Scripts\activate
```

macOS/Linux:
```
 source venv/bin/activate
```

Install requirements:
```
 pip install -r requirements.txt
```

Setup the database:
```
 python3 manage.py migrate
```

Start the server:
```
 python3 manage.py runserver
```

Application should now be running on http://127.0.0.1:8000/

The regular users are bob:bob123 and alice:alice123.

The admin is admin:admin123

Once you are done, you can exit the virtual environment by running:
```
 deactivate
```