import os

print(f"Current File Path: {os.getcwd()}")  # Prints the current working directory


def shout(func):
    def wrapper(*args, **kwargs):
        result = func(*args, **kwargs)
        return result.upper()
    return wrapper

@shout
def get_greet_message(name):
    return greet(name)

discord_user = os.getenv("DISCORD_USER")
if not discord_user:
    print("Please set the 'DISCORD_USER' environment variable and try again.")
    raise ValueError("Environment variable 'DISCORD_USER' is not set")
else:
    greet_message = get_greet_message(discord_user)
    print(greet_message)  # Prints the greeting message in uppercase


def greet(name):
    return f"Hello {name}"
