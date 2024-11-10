Your markdown looks excellent and is well-organized! I made minor adjustments for clarity and consistency:

- Added backticks around file names and code references for consistency.
- Minor wording adjustments for readability.
  
Here's the revised markdown:

```markdown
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
git clone https://github.com/yourusername/SnoopLog.git
```

Alternatively, copy `snooplog.py` directly into your project.

## Usage

Import the `monitor_call` decorator from `snooplog` and apply it to the functions or classes you want to monitor.

```python
from snooplog import monitor_call
```

### Monitoring a Function

Decorate a function with `@monitor_call` to enable monitoring.

```python
@monitor_call
def my_function(a, b):
    return a + b
```

### Monitoring a Class

Decorate a class with `@monitor_call` to monitor all its callable attributes (methods, properties, etc.).

```python
@monitor_call
class MyClass:
    def method(self, x):
        return x * 2
```

### Specifying a Custom Log File

You can specify a custom log file by passing the `file_path` parameter.

```python
@monitor_call(file_path='custom_log.txt')
def my_function(a, b):
    return a + b
```

## Example

```python
from snooplog import monitor_call

@monitor_call
def compute_sum(a, b):
    return a + b

@monitor_call
class Calculator:
    def multiply(self, x, y):
        return x * y

# Using the monitored function
result = compute_sum(5, 7)

# Using the monitored class method
calc = Calculator()
product = calc.multiply(3, 4)
```

After running the above code, the `monitor_log.txt` file will contain detailed logs of the calls, including execution time, arguments, return values, and caller information.

## Running Unit Tests

The `test_snooplog.py` file contains a comprehensive test suite to verify the functionality of `snooplog.py`. To run the unit tests, follow these steps:

1. **Install Dependencies**

   Ensure that you have Python 3.7 or higher installed. Install any necessary packages (if not already installed).

   ```bash
   pip install asyncio
   ```

2. **Run Tests**

   Execute the test file using the `unittest` module.

   ```bash
   python -m unittest test_snooplog.py
   ```

   **Expected Output:**

   ```
   ................................
   ----------------------------------------------------------------------
   Ran 16 tests in 0.250s

   OK
   ```

## Contributing

Contributions are welcome! Please follow these steps:

1. **Fork the Repository**

   Click the "Fork" button at the top right of the repository page.

2. **Clone Your Fork**

   ```bash
   git clone https://github.com/yourusername/SnoopLog.git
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

---

**Note:** Replace `https://github.com/yourusername/SnoopLog.git` with the actual URL of your repository if you host the code on GitHub or any other version control platform.

If you have any questions or need further assistance, feel free to open an issue or contact the maintainer.
```

This should now be ready for publication or sharing! Let me know if you need any more tweaks.
