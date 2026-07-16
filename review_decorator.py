import os

print(f"Current File Path: {os.getcwd()}")  # Prints the current working directory


def shout(func):
    def wrapper(*args, **kwargs):
        result = func(*args, **kwargs)
        return result.upper()
    return wrapper

@shout
discord_user = os.getenv("DISCORD_USER")
if not discord_user:
    raise ValueError("Environment variable 'DISCORD_USER' is not set")

greet("moses")   # "HELLO MOSES"