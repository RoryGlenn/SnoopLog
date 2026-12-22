# SnoopLog

`SnoopLog` is a Python module designed to monitor and log calls to functions, methods, properties, and various callable objects. It records execution time, return values, exceptions, and caller information by writing detailed logs to a specified file.

## Features

- **Supports Various Callables**: Functions, methods, async functions, generator functions, properties, static methods, class methods, partial functions, and callable instances.
- **Detailed Logging**: Captures execution time, arguments, return values, exceptions, caller's file and line number, and the function's qualified name.
- **Asynchronous Support**: Handles both synchronous and asynchronous functions seamlessly.
- **Nested Monitoring**: Works correctly even when functions are nested or decorated multiple times.

## Table of Contents

- [Installation](#installation)
- [Usage](#usage)
  - [Monitoring a Function](#monitoring-a-function)
  - [Monitoring a Class](#monitoring-a-class)
  - [Specifying a Custom Log File](#specifying-a-custom-log-file)
- [Example](#example)
- [Running Unit Tests](#running-unit-tests)
- [Contributing](#contributing)
- [License](#license)

## Installation

Clone the repository or download the `snooplog.py` file and place it in your project directory.

```bash
git clone https://github.com/RoryGlenn/SnoopLog.git
```

Alternatively, copy `snooplog.py` directly into your project.

## Usage

Import the `snoop` decorator from `snooplog` and apply it to the functions or classes you want to monitor.

```python
from snooplog import snoop
```

### Monitoring a Function

Decorate a function with `@snoop` to enable monitoring.

```python
@snoop
def my_function(a, b):
    return a + b
```

### Monitoring a Class

Decorate a class with `@snoop` to monitor all its callable attributes (methods, properties, etc.).

```python
@snoop
class MyClass:
    def method(self, x):
        return x * 2
```

### Specifying a Custom Log File

You can specify a custom log file by passing the `file_path` parameter.

```python
@snoop(file_path='custom_log.txt')
def my_function(a, b):
    return a + b
```

## Example

```python
from snooplog import snoop

@snoop
def compute_sum(a, b):
    return a + b

@snoop
class Calculator:
    def multiply(self, x, y):
        return x * y

# Using the monitored function
result = compute_sum(5, 7)

# Using the monitored class method
calc = Calculator()
product = calc.multiply(3, 4)
```

After running the above code, the `snooplog.txt` file will contain detailed logs of the calls, including execution time, arguments, return values, and caller information.

## Running Unit Tests

From the repository root, run the suite with Python 3.13, the version used by
the project’s CI. The tests use Python’s standard library, including `asyncio`.

```bash
python -m unittest test_snooplog.py
```

## Contributing

Contributions are welcome! Please follow these steps:

1. **Fork the Repository**

   Click the "Fork" button at the top right of the repository page.

2. **Clone your fork with the signed-in GitHub CLI**

   ```bash
   gh repo clone "$(gh api user --jq .login)/SnoopLog"
   cd SnoopLog
   ```

3. **Create a Feature Branch**

   ```bash
   git checkout -b feature/your-feature-name
   ```

4. **Make Changes**

   Implement your feature or bug fix.

5. **Run Tests**

   Ensure all tests pass.

   ```bash
   python -m unittest test_snooplog.py
   ```

6. **Commit Changes**

   ```bash
   git commit -am "Add your commit message here"
   ```

7. **Push to Your Fork**

   ```bash
   git push origin feature/your-feature-name
   ```

8. **Submit a Pull Request**

   Go to the original repository and submit a pull request from your fork.

## License

This project is licensed under the MIT License.
