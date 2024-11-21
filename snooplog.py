"""
snooplog.py

This module provides a decorator, `snoop`, for monitoring function calls, methods,
properties, and generator functions in Python. It records various details about each
call, including execution time, return values, exceptions, and caller information.
The decorator allows custom recording functions, enabling users to control how
and where log entries are recorded.

Functions
---------
snoop(obj, file_path, record_func)
    Decorator to monitor calls to functions, methods, and classes, including decorated
    functions. Records details by writing to a log file or using a custom recording function.

_create_record_data(func, func_type, args, kwargs, exec_time, return_value, exception)
    Creates a dictionary containing the record data for a function call.

_get_func_name(func)
    Retrieves the fully qualified name of a function.

_get_caller_info()
    Retrieves information about the caller, including function name, file, and line number.

_handle_record(record_data, file_path, record_func)
    Handles recording of function call data, either by using a custom function or writing to a file.

_format_log_message(record_data)
    Formats a log message string from the record data.

_wrap_generator(gen, func_name, file_path, record_func)
    Wraps a generator to log each yielded value and any exceptions raised during iteration.
"""

import os
import time
import functools
import inspect
from typing import Any, Callable, Optional, Dict, Tuple


def snoop(
    obj: Optional[Any] = None,
    *,
    file_path: str = "snooplog.txt",
    record_func: Optional[Callable] = None,
) -> Any:
    """
    Decorator to monitor calls to functions, methods, properties, or classes.
    Records execution time, return values, exceptions, and caller information.
    Supports custom recording logic through the `record_func` parameter.

    Parameters
    ----------
    obj : Any, optional
        The target function, method, or class to be monitored.
    file_path : str, optional
        The path to the log file. Defaults to 'snooplog.txt'.
    record_func : Callable, optional
        A user-defined function that records function call details. If provided,
        `file_path` is ignored.

    Returns
    -------
    Any
        The decorated or modified version of `obj`.
    """
    if obj is None:

        def wrapper(func_or_class: Any) -> Any:
            return snoop(func_or_class, file_path=file_path, record_func=record_func)

        return wrapper

    if inspect.isclass(obj):
        for attr_name, attr_value in vars(obj).items():
            if isinstance(attr_value, staticmethod):
                wrapped_static = snoop(
                    attr_value.__func__, file_path=file_path, record_func=record_func
                )
                setattr(obj, attr_name, staticmethod(wrapped_static))
            elif callable(attr_value):
                decorated_attr = snoop(
                    attr_value, file_path=file_path, record_func=record_func
                )
                setattr(obj, attr_name, decorated_attr)
        return obj
    elif inspect.isfunction(obj) or inspect.ismethod(obj):
        return _decorate_function(obj, file_path, record_func)
    return _decorate_function(obj, file_path, record_func)


def _decorate_function(
    func: Callable, file_path: str, record_func: Optional[Callable]
) -> Callable:
    """
    Decorates a function to monitor and record its execution details, supporting
    async, generator, and synchronous functions.

    Parameters
    ----------
    func : Callable
        The function to be decorated.
    file_path : str
        Path to the log file.
    record_func : Callable, optional
        A custom recording function for logging details.

    Returns
    -------
    Callable
        The wrapped function with logging capabilities.
    """
    if inspect.iscoroutinefunction(func):

        @functools.wraps(func)
        async def async_wrapper(*args: Any, **kwargs: Any) -> Any:
            start_time = time.perf_counter()
            try:
                result = await func(*args, **kwargs)
                exec_time = time.perf_counter() - start_time
                record_data = _create_record_data(
                    func, "Async function", args, kwargs, exec_time, result, None
                )
                _handle_record(record_data, file_path, record_func)
                return result
            except Exception as e:
                exec_time = time.perf_counter() - start_time
                record_data = _create_record_data(
                    func, "Async function", args, kwargs, exec_time, None, e
                )
                _handle_record(record_data, file_path, record_func)
                raise

        return async_wrapper

    if inspect.isgeneratorfunction(func):

        @functools.wraps(func)
        def generator_wrapper(*args: Any, **kwargs: Any) -> Any:
            gen = func(*args, **kwargs)
            func_name = _get_func_name(func)
            record_data = _create_record_data(
                func, "Generator function", args, kwargs, 0, gen, None
            )
            _handle_record(record_data, file_path, record_func)
            return _wrap_generator(gen, func_name, file_path, record_func)

        return generator_wrapper

    @functools.wraps(func)
    def wrapper(*args: Any, **kwargs: Any) -> Any:
        start_time = time.perf_counter()
        try:
            result = func(*args, **kwargs)
            exec_time = time.perf_counter() - start_time
            record_data = _create_record_data(
                func, "Function", args, kwargs, exec_time, result, None
            )
            _handle_record(record_data, file_path, record_func)
            return result
        except Exception as e:
            exec_time = time.perf_counter() - start_time
            record_data = _create_record_data(
                func, "Function", args, kwargs, exec_time, None, e
            )
            _handle_record(record_data, file_path, record_func)
            raise

    return wrapper


def _create_record_data(
    func: Callable,
    func_type: str,
    args: Tuple,
    kwargs: Dict,
    exec_time: float,
    return_value: Any,
    exception: Optional[Exception],
) -> Dict:
    """
    Creates a dictionary containing data for a function call record.

    Parameters
    ----------
    func : Callable
        The function being recorded.
    func_type : str
        Type of function (e.g., "Async function", "Function").
    args : Tuple
        Positional arguments passed to the function.
    kwargs : Dict
        Keyword arguments passed to the function.
    exec_time : float
        Execution time of the function in seconds.
    return_value : Any
        The return value of the function.
    exception : Exception, optional
        Exception raised by the function, if any.

    Returns
    -------
    Dict
        Dictionary containing the function call record.
    """
    func_name = _get_func_name(func)
    return {
        "func_type": func_type,
        "func_name": func_name,
        "args": args,
        "kwargs": kwargs,
        "exec_time": exec_time,
        "return_value": return_value,
        "exception": exception,
        "caller_info": _get_caller_info(),
    }


def _get_func_name(func: Callable) -> str:
    """
    Retrieves the fully qualified name of a function.

    Parameters
    ----------
    func : Callable
        The function whose name is to be retrieved.

    Returns
    -------
    str
        Fully qualified name of the function.
    """
    func_module = getattr(func, "__module__", "unknown_module")
    func_name = getattr(func, "__name__", "unknown_function")
    func_qualname = getattr(func, "__qualname__", func_name)
    return f"{func_module}.{func_qualname}"


def _get_caller_info() -> str:
    try:
        # Skip frames until we find one that is outside of monitor_call.py
        frame = inspect.currentframe()
        while frame:
            frame = frame.f_back
            if frame is None:
                break
            if frame.f_code.co_filename != __file__:
                break
        if frame is not None:
            caller_info = inspect.getframeinfo(frame)
            caller_name = caller_info.function
            caller_file = os.path.relpath(caller_info.filename)
            caller_line = caller_info.lineno
        else:
            # If unable to find such frame, set defaults
            caller_name = "Unknown"
            caller_file = "Unknown"
            caller_line = 0
    except Exception:
        # If unable to retrieve caller info, set defaults
        caller_name = "Unknown"
        caller_file = "Unknown"
        caller_line = 0

    return f"'{caller_name}' in {caller_file}:{caller_line}"


def _handle_record(
    record_data: Dict, file_path: str, record_func: Optional[Callable]
) -> None:
    """
    Handles the recording of function call data using a custom record function or logging to a file.

    Parameters
    ----------
    record_data : Dict
        The data to be recorded.
    file_path : str
        The path to the log file.
    record_func : Callable, optional
        A user-defined function that records the data.
    """
    if record_func:
        try:
            record_func(record_data)
        except Exception:
            pass
    else:
        log_message = _format_log_message(record_data)
        with open(file_path, "a", encoding="utf-8") as f:
            f.write(log_message + "\n")


def _format_log_message(record_data: Dict) -> str:
    """
    Formats a log message from the record data.

    Parameters
    ----------
    record_data : Dict
        Dictionary containing function call record data.

    Returns
    -------
    str
        Formatted log message string.
    """
    func_type = record_data["func_type"]
    func_name = record_data["func_name"]
    caller_info = record_data["caller_info"]
    args = ", ".join(repr(arg) for arg in record_data["args"])
    kwargs = ", ".join(f"{k}={v!r}" for k, v in record_data["kwargs"].items())
    all_args = ", ".join(filter(None, [args, kwargs]))
    exec_time = f"{record_data['exec_time']:.6f}s"

    if record_data["exception"]:
        exception_info = f"Exception: {repr(record_data['exception'])}"
        log_message = (
            f"{func_type} '{func_name}' called by {caller_info}\n"
            f"Arguments: {all_args}\n"
            f"Execution time: {exec_time}\n"
            f"{exception_info}"
        )
    else:
        return_value = record_data["return_value"]
        log_message = (
            f"{func_type} '{func_name}' called by {caller_info}\n"
            f"Arguments: {all_args}\n"
            f"Execution time: {exec_time}\n"
            f"Return value: {return_value!r}"
            "\n"
        )
    return log_message


def _wrap_generator(
    gen: Any, func_name: str, file_path: str, record_func: Optional[Callable]
) -> Any:
    """
    Wraps a generator to log each yielded value and exceptions raised during iteration.

    Parameters
    ----------
    gen : Generator
        The generator to wrap.
    func_name : str
        Name of the generator function.
    file_path : str
        Path to the log file.
    record_func : Callable, optional
        Custom recording function for logging.

    Yields
    ------
    Any
        The next value yielded by the generator.
    """
    while True:
        try:
            value = next(gen)
            record_data = {
                "func_type": "Generator function",
                "func_name": func_name,
                "args": (),
                "kwargs": {},
                "exec_time": 0,
                "return_value": value,
                "exception": None,
                "caller_info": _get_caller_info(),
            }
            _handle_record(record_data, file_path, record_func)
            yield value
        except StopIteration:
            break
        except Exception as e:
            record_data = {
                "func_type": "Generator function",
                "func_name": func_name,
                "args": (),
                "kwargs": {},
                "exec_time": 0,
                "return_value": None,
                "exception": e,
                "caller_info": _get_caller_info(),
            }
            _handle_record(record_data, file_path, record_func)
            raise
