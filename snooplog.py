# SnoopLog `SnoopLog` is a Python module designed to monitor and log calls to functions, methods, properties, and various callable objects.


import functools
import inspect
import sys
import types
import asyncio
import time
import os
from typing import Any, Callable, Generator, Optional, Union, Awaitable

T = Callable[..., Any]


def monitor_call(obj: Any, file_path: str = "monitor_log.txt") -> Any:
    """
    Decorator to monitor calls to functions, methods, properties, including already decorated functions.
    Records execution time, return values, exceptions, and caller's file and line number by writing to a log file.

    Parameters
    ----------
    obj : Any
        The target function, method, class, or property to be monitored.
    file_path : str, optional
        The path to the log file. Defaults to 'monitor_log.txt'.

    Returns
    -------
    Any
        The monitored version of the input `obj`.
    """
    if hasattr(obj, "_is_monitored"):
        return obj  # Already monitored

    if isinstance(obj, property):
        return _monitor_property(obj, file_path)

    elif isinstance(obj, (staticmethod, classmethod)):
        return _monitor_static_or_classmethod(obj, file_path)

    elif isinstance(obj, type):
        return _monitor_class(obj, file_path)

    elif isinstance(obj, functools.partial):
        return _monitor_partial_function(obj, file_path)

    elif callable(obj) and not isinstance(
        obj, (types.FunctionType, types.BuiltinFunctionType, types.MethodType, type)
    ):
        return _monitor_callable_instance(obj, file_path)

    elif isinstance(
        obj, (types.FunctionType, types.BuiltinFunctionType, types.MethodType)
    ):
        return _monitor_function_or_method(obj, file_path)

    else:
        # Return the object unmodified if it's not a callable we can decorate
        return obj


def _monitor_property(prop: property, file_path: str) -> property:
    """
    Monitor a property by wrapping its getter, setter, and deleter methods.

    Parameters
    ----------
    prop : property
        The property to be monitored.
    file_path : str
        The path to the log file.

    Returns
    -------
    property
        The monitored property.
    """
    fget = prop.fget
    fset = prop.fset
    fdel = prop.fdel

    # Monitor the fget, fset, fdel methods
    monitored_property = property(
        fget=monitor_call(fget, file_path) if fget else None,
        fset=monitor_call(fset, file_path) if fset else None,
        fdel=monitor_call(fdel, file_path) if fdel else None,
        doc=prop.__doc__,
    )
    return monitored_property


def _monitor_static_or_classmethod(
    method: Union[staticmethod, classmethod], file_path: str
) -> Union[staticmethod, classmethod]:
    """
    Monitor a staticmethod or classmethod.

    Parameters
    ----------
    method : staticmethod or classmethod
        The method to be monitored.
    file_path : str
        The path to the log file.

    Returns
    -------
    staticmethod or classmethod
        The monitored method.
    """
    original_func = method.__func__
    if hasattr(original_func, "_is_monitored"):
        return method  # Already monitored

    wrapped_func = monitor_call(original_func, file_path)
    if isinstance(method, staticmethod):
        return staticmethod(wrapped_func)
    else:
        return classmethod(wrapped_func)


def _monitor_class(cls: type, file_path: str) -> type:
    """
    Monitor all callable attributes of a class.

    Parameters
    ----------
    cls : type
        The class to be monitored.
    file_path : str
        The path to the log file.

    Returns
    -------
    type
        The monitored class.
    """
    if hasattr(cls, "_is_monitored"):
        return cls  # Already monitored
    for attr_name, attr_value in cls.__dict__.items():
        if isinstance(
            attr_value,
            (
                types.FunctionType,
                staticmethod,
                classmethod,
                property,
                types.BuiltinFunctionType,
            ),
        ):
            setattr(cls, attr_name, monitor_call(attr_value, file_path))
    cls._is_monitored = True
    return cls


def _monitor_partial_function(
    partial_func: functools.partial, file_path: str
) -> functools.partial:
    """
    Monitor a partial function.

    Parameters
    ----------
    partial_func : functools.partial
        The partial function to be monitored.
    file_path : str
        The path to the log file.

    Returns
    -------
    functools.partial
        The monitored partial function.
    """
    original_func = partial_func.func
    if hasattr(original_func, "_is_monitored"):
        return partial_func  # Already monitored
    wrapped_func = monitor_call(original_func, file_path)
    new_partial_func = functools.partial(
        wrapped_func, *partial_func.args, **partial_func.keywords
    )
    new_partial_func._is_monitored = True
    return new_partial_func


def _monitor_callable_instance(obj: Any, file_path: str) -> Any:
    """
    Monitor a callable instance (an object with a __call__ method).

    Parameters
    ----------
    obj : Any
        The callable instance to be monitored.
    file_path : str
        The path to the log file.

    Returns
    -------
    Any
        The monitored callable instance.
    """
    original_call = obj.__call__

    if hasattr(original_call, "_is_monitored"):
        return obj  # Already monitored

    # For bound methods, wrap the __call__.__func__
    if isinstance(original_call, types.MethodType):
        wrapped_call = types.MethodType(
            monitor_call(original_call.__func__, file_path), original_call.__self__
        )
    else:
        wrapped_call = monitor_call(original_call, file_path)

    obj.__call__ = wrapped_call
    obj._is_monitored = True
    return obj


def _monitor_function_or_method(func: Callable, file_path: str) -> Callable:
    """
    Monitor a function or method.

    Parameters
    ----------
    func : Callable
        The function or method to be monitored.
    file_path : str
        The path to the log file.

    Returns
    -------
    Callable
        The monitored function or method.
    """
    if hasattr(func, "_is_monitored"):
        return func  # Already monitored

    wrapper_func = _create_wrapper(func, file_path)
    wrapper_func._is_monitored = True
    return wrapper_func


def _create_wrapper(func: Callable, file_path: str) -> Callable:
    """
    Create an appropriate wrapper for the given function based on its type.

    Parameters
    ----------
    func : Callable
        The function to wrap.
    file_path : str
        The path to the log file.

    Returns
    -------
    Callable
        The wrapped function.
    """
    if inspect.iscoroutinefunction(func):
        return _create_async_wrapper(func, file_path)
    elif inspect.isgeneratorfunction(func):
        return _create_generator_wrapper(func, file_path)
    else:
        return _create_sync_wrapper(func, file_path)


def _create_async_wrapper(
    func: Callable[..., Awaitable[Any]], file_path: str
) -> Callable[..., Awaitable[Any]]:
    """
    Create a wrapper for an asynchronous function.

    Parameters
    ----------
    func : Callable[..., Awaitable[Any]]
        The async function to wrap.
    file_path : str
        The path to the log file.

    Returns
    -------
    Callable[..., Awaitable[Any]]
        The wrapped async function.
    """

    @functools.wraps(func)
    async def async_wrapper(*args: Any, **kwargs: Any) -> Any:
        start_time = time.perf_counter()
        try:
            result = await func(*args, **kwargs)
            elapsed_time = time.perf_counter() - start_time
            await _log_call_async(
                func,
                args,
                kwargs,
                elapsed_time,
                result,
                exception=None,
                file_path=file_path,
            )
            return result
        except Exception as e:
            elapsed_time = time.perf_counter() - start_time
            await _log_call_async(
                func,
                args,
                kwargs,
                elapsed_time,
                result=None,
                exception=e,
                file_path=file_path,
            )
            raise

    async_wrapper._is_monitored = True
    return async_wrapper


def _create_generator_wrapper(
    func: Callable[..., Generator[Any, None, None]], file_path: str
) -> Callable[..., Generator[Any, None, None]]:
    """
    Create a wrapper for a generator function.

    Parameters
    ----------
    func : Callable[..., Generator[Any, None, None]]
        The generator function to wrap.
    file_path : str
        The path to the log file.

    Returns
    -------
    Callable[..., Generator[Any, None, None]]
        The wrapped generator function.
    """

    @functools.wraps(func)
    def generator_wrapper(*args: Any, **kwargs: Any) -> Generator[Any, None, None]:
        start_time = time.perf_counter()
        try:
            gen = func(*args, **kwargs)
            elapsed_time = time.perf_counter() - start_time

            # Log the initial call to the generator function
            _log_call(
                func=func,
                args=args,
                kwargs=kwargs,
                elapsed_time=elapsed_time,
                result=gen,
                exception=None,
                file_path=file_path,
            )

            return _wrap_generator(gen, func, args, kwargs, file_path)
        except Exception as e:
            elapsed_time = time.perf_counter() - start_time

            # Log the exception raised during generator creation
            _log_call(
                func=func,
                args=args,
                kwargs=kwargs,
                elapsed_time=elapsed_time,
                result=None,
                exception=e,
                file_path=file_path,
            )

            raise

    generator_wrapper._is_monitored = True
    return generator_wrapper


def _wrap_generator(
    gen: Generator[Any, None, None],
    func: Callable,
    args: Any,
    kwargs: Any,
    file_path: str,
) -> Generator[Any, None, None]:
    """
    Wrap a generator to log each yielded value and any exceptions raised during iteration.

    Parameters
    ----------
    gen : Generator[Any, None, None]
        The generator object to wrap.
    func : Callable
        The original generator function being monitored.
    args : Any
        Positional arguments passed to the generator function.
    kwargs : Any
        Keyword arguments passed to the generator function.
    file_path : str
        The path to the log file.

    Yields
    ------
    Any
        The next value yielded by the generator.
    """
    try:
        while True:
            start_time = time.perf_counter()
            try:
                value = next(gen)
                elapsed_time = time.perf_counter() - start_time

                # Log the yielded value using _log_call
                _log_call(
                    func=func,
                    args=args,
                    kwargs=kwargs,
                    elapsed_time=elapsed_time,
                    result=value,
                    exception=None,
                    file_path=file_path,
                )

                yield value
            except StopIteration:
                # Generator is exhausted
                break
            except Exception as e:
                elapsed_time = time.perf_counter() - start_time

                # Log the exception using _log_call
                _log_call(
                    func=func,
                    args=args,
                    kwargs=kwargs,
                    elapsed_time=elapsed_time,
                    result=None,
                    exception=e,
                    file_path=file_path,
                )

                # Re-raise the exception to maintain generator behavior
                raise
    except Exception:
        # Handle any unexpected exceptions in the generator wrapper itself
        raise


def _create_sync_wrapper(
    func: Callable[..., Any], file_path: str
) -> Callable[..., Any]:
    """
    Create a wrapper for a synchronous function.

    Parameters
    ----------
    func : Callable[..., Any]
        The synchronous function to wrap.
    file_path : str
        The path to the log file.

    Returns
    -------
    Callable[..., Any]
        The wrapped function.
    """

    @functools.wraps(func)
    def wrapper(*args: Any, **kwargs: Any) -> Any:
        start_time = time.perf_counter()
        try:
            result = func(*args, **kwargs)
            elapsed_time = time.perf_counter() - start_time
            _log_call(
                func,
                args,
                kwargs,
                elapsed_time,
                result,
                exception=None,
                file_path=file_path,
            )
            return result
        except Exception as e:
            elapsed_time = time.perf_counter() - start_time
            _log_call(
                func,
                args,
                kwargs,
                elapsed_time,
                result=None,
                exception=e,
                file_path=file_path,
            )
            raise

    wrapper._is_monitored = True
    return wrapper


def _log_call(
    func: Callable,
    args: Any,
    kwargs: Any,
    elapsed_time: float,
    result: Optional[Any] = None,
    exception: Optional[Exception] = None,
    file_path: str = "monitor_log.txt",
) -> None:
    """
    Log the call to the function by writing to a file, including caller information,
    arguments, execution time, return value, exceptions, and the module's relative path.

    Parameters
    ----------
    func : Callable
        The function being called.
    args : Any
        Positional arguments passed to the function.
    kwargs : Any
        Keyword arguments passed to the function.
    elapsed_time : float
        Execution time of the function in seconds.
    result : Any, optional
        The return value of the function.
    exception : Exception, optional
        The exception raised by the function, if any.
    file_path : str, optional
        The path to the log file.
    """
    message = _create_log_message(func, args, kwargs, elapsed_time, result, exception)
    _write_to_file(message, file_path)


async def _log_call_async(
    func: Callable,
    args: Any,
    kwargs: Any,
    elapsed_time: float,
    result: Optional[Any] = None,
    exception: Optional[Exception] = None,
    file_path: str = "monitor_log.txt",
) -> None:
    """
    Asynchronous version of _log_call.

    Parameters
    ----------
    func : Callable
        The function being called.
    args : Any
        Positional arguments passed to the function.
    kwargs : Any
        Keyword arguments passed to the function.
    elapsed_time : float
        Execution time of the function in seconds.
    result : Any, optional
        The return value of the function.
    exception : Exception, optional
        The exception raised by the function, if any.
    file_path : str, optional
        The path to the log file.
    """
    message = _create_log_message(func, args, kwargs, elapsed_time, result, exception)
    await _write_to_file_async(message, file_path)


def _create_log_message(
    func: Callable,
    args: Any,
    kwargs: Any,
    elapsed_time: float,
    result: Optional[Any],
    exception: Optional[Exception],
) -> str:
    """
    Create the log message string.

    Parameters
    ----------
    func : Callable
        The function being called.
    args : Any
        Positional arguments passed to the function.
    kwargs : Any
        Keyword arguments passed to the function.
    elapsed_time : float
        Execution time of the function in seconds.
    result : Any, optional
        The return value of the function.
    exception : Exception, optional
        The exception raised by the function, if any.

    Returns
    -------
    str
        The formatted log message.
    """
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

    func_type = _get_function_type(func)

    # Determine if the function is a method and exclude 'self' or 'cls' from arguments
    is_method = False
    try:
        sig = inspect.signature(func)
        params = sig.parameters
        if params:
            first_param = next(iter(params.values()))
            if first_param.name in ("self", "cls"):
                is_method = True
    except (ValueError, TypeError):
        # Unsupported callable, assume not a method
        pass

    args_to_log = args[1:] if is_method else args

    # Prepare arguments for logging
    arg_str = ", ".join(repr(a) for a in args_to_log)
    kwarg_str = ", ".join(f"{k}={v!r}" for k, v in kwargs.items())
    all_args = ", ".join(filter(None, [arg_str, kwarg_str]))

    # Include module's relative path and function's qualified name
    func_name = f"{func.__module__}.{func.__qualname__}"

    message = (
        f"{func_type} '{func_name}' called by '{caller_name}' "
        f"in {caller_file}:{caller_line}\n"
        f"Arguments: {all_args}\n"
        f"Execution time: {elapsed_time:.6f}s"
    )

    if exception is not None:
        message += f"\nException: {exception!r}\n"
    else:
        message += f"\nReturn value: {result!r}\n"

    return message


def _write_to_file(message: str, file_path: str = "monitor_log.txt") -> None:
    """
    Write the log message to the specified file.

    Parameters
    ----------
    message : str
        The log message to write.
    file_path : str, optional
        The path to the log file.
    """
    try:
        with open(file_path, "a", encoding="utf-8") as f:
            f.write(message + "\n")
    except Exception as e:
        # If writing to the log file fails, print the error to stderr
        print(f"Failed to write to log file {file_path}: {e}", file=sys.stderr)


async def _write_to_file_async(
    message: str, file_path: str = "monitor_log.txt"
) -> None:
    """
    Asynchronous version of _write_to_file.

    Parameters
    ----------
    message : str
        The log message to write.
    file_path : str, optional
        The path to the log file.
    """
    loop = asyncio.get_event_loop()
    await loop.run_in_executor(None, _write_to_file, message, file_path)


def _get_function_type(func: Callable) -> str:
    """
    Determine the type of the function (e.g., 'Async function', 'Generator function', 'Function').

    Parameters
    ----------
    func : Callable
        The function to examine.

    Returns
    -------
    str
        A string representing the function type.
    """
    if inspect.iscoroutinefunction(func):
        return "Async function"
    elif inspect.isgeneratorfunction(func):
        return "Generator function"
    else:
        return "Function"
