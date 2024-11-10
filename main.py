import json
import requests
from snooplog import snoop
import sqlite3


def json_recorder(record_data):
    """
    Records function call data in a JSON file.

    Parameters
    ----------
    record_data : dict
        The data to be recorded, including function name, arguments, execution time, etc.
    """
    with open("json_log.json", "a") as f:
        json.dump(record_data, f)
        f.write("\n")  # Add a newline to separate each JSON object


def api_recorder(record_data):
    """
    Sends function call data to an external API for logging.

    Parameters
    ----------
    record_data : dict
        The data to be sent, including function name, arguments, execution time, etc.
    """
    api_url = "https://example.com/api/log"
    try:
        response = requests.post(api_url, json=record_data)
        response.raise_for_status()  # Raise an error for any unsuccessful responses
    except requests.exceptions.RequestException as e:
        print(f"Failed to log data to API: {e}")


def db_recorder(record_data):
    """
    Records function call data in a database table.

    Parameters
    ----------
    record_data : dict
        The data to be recorded, including function name, arguments, execution time, etc.
    """
    with sqlite3.connect("logs.db") as conn:
        cursor = conn.cursor()
        cursor.execute(
            """
            INSERT INTO function_logs (func_name, args, kwargs, exec_time, return_value, exception, caller_info)
            VALUES (?, ?, ?, ?, ?, ?, ?)
        """,
            (
                record_data["func_name"],
                str(record_data["args"]),
                str(record_data["kwargs"]),
                record_data["exec_time"],
                str(record_data["return_value"]),
                str(record_data["exception"]),
                record_data["caller_info"],
            ),
        )
        conn.commit()


@snoop(record_func=api_recorder)
def example_function_api_recorder(x, y):
    return x * y


@snoop(record_func=json_recorder)
def example_function_json_recorder(x, y):
    return x + y


def main():
    example_function_api_recorder(3, 4)
    example_function_json_recorder(2, 5)


    # Set up database connection and table (only needs to be done once)
    conn = sqlite3.connect("logs.db")
    cursor = conn.cursor()
    cursor.execute(
        """
        CREATE TABLE IF NOT EXISTS function_logs (
            func_name TEXT,
            args TEXT,
            kwargs TEXT,
            exec_time REAL,
            return_value TEXT,
            exception TEXT,
            caller_info TEXT
        )
    """
    )
    conn.commit()



if __name__ == "__main__":
    main()
