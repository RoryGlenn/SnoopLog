# test_monitor_call.py

import unittest
import asyncio
import functools
import types
import os
import re
from unittest.mock import patch, mock_open
from monitor_call import monitor_call
from typing import Any, Generator, List


class TestMonitorCall(unittest.TestCase):
    """
    Test suite for the monitor_call.py module.
    """

    @patch("monitor_call.open", new_callable=mock_open)
    def test_function_with_timing_and_return_value(self, mock_file: Any) -> None:
        """
        Test that a regular function is monitored correctly, including timing and return value.

        Parameters
        ----------
        mock_file : Any
            The mock object for the open function.
        """

        @monitor_call
        def func(a: int, b: int) -> int:
            return a + b

        result = func(2, 3)
        self.assertEqual(result, 5)

        mock_file.assert_called_with("monitor_log.txt", "a", encoding="utf-8")
        file_handle = mock_file()
        written_content = "".join(
            call.args[0] for call in file_handle.write.call_args_list
        )

        func_name = f"{func.__module__}.{func.__qualname__}"

        # Use regex for flexible matching
        pattern = re.compile(
            rf"Function '{re.escape(func_name)}' called by '.*' in .+:\d+\n"
            r"Arguments: 2, 3\n"
            r"Execution time: [\d\.]+s\n"
            r"Return value: 5\n"
        )
        self.assertRegex(written_content, pattern)

    @patch("monitor_call.open", new_callable=mock_open)
    def test_function_with_exception(self, mock_file: Any) -> None:
        """
        Test that a function raising an exception is monitored correctly.

        Parameters
        ----------
        mock_file : Any
            The mock object for the open function.
        """

        @monitor_call
        def func(a: int, b: int) -> int:
            raise ValueError("Test exception")

        with self.assertRaises(ValueError):
            func(2, 3)

        mock_file.assert_called_with("monitor_log.txt", "a", encoding="utf-8")
        file_handle = mock_file()
        written_content = "".join(
            call.args[0] for call in file_handle.write.call_args_list
        )

        func_name = f"{func.__module__}.{func.__qualname__}"

        pattern = re.compile(
            rf"Function '{re.escape(func_name)}' called by '.*' in .+:\d+\n"
            r"Arguments: 2, 3\n"
            r"Execution time: [\d\.]+s\n"
            r"Exception: ValueError\('Test exception'\)\n"
        )
        self.assertRegex(written_content, pattern)

    @patch("monitor_call.open", new_callable=mock_open)
    def test_async_function_with_timing_and_return_value(self, mock_file: Any) -> None:
        """
        Test that an async function is monitored correctly, including timing and return value.

        Parameters
        ----------
        mock_file : Any
            The mock object for the open function.
        """

        @monitor_call
        async def async_func(a: int, b: int) -> int:
            await asyncio.sleep(0.1)
            return a + b

        async def test_async() -> None:
            result = await async_func(2, 3)
            self.assertEqual(result, 5)

            mock_file.assert_called_with("monitor_log.txt", "a", encoding="utf-8")
            file_handle = mock_file()
            written_content = "".join(
                call.args[0] for call in file_handle.write.call_args_list
            )

            func_name = f"{async_func.__module__}.{async_func.__qualname__}"

            pattern = re.compile(
                rf"Async function '{re.escape(func_name)}' called by '.*' in .+:\d+\n"
                r"Arguments: 2, 3\n"
                r"Execution time: [\d\.]+s\n"
                r"Return value: 5\n"
            )
            self.assertRegex(written_content, pattern)

        asyncio.run(test_async())

    @patch("monitor_call.open", new_callable=mock_open)
    def test_async_function_with_exception(self, mock_file: Any) -> None:
        """
        Test that an async function raising an exception is monitored correctly.

        Parameters
        ----------
        mock_file : Any
            The mock object for the open function.
        """

        @monitor_call
        async def async_func(a: int, b: int) -> int:
            await asyncio.sleep(0.1)
            raise ValueError("Async exception")

        async def test_async() -> None:
            with self.assertRaises(ValueError):
                await async_func(2, 3)

            mock_file.assert_called_with("monitor_log.txt", "a", encoding="utf-8")
            file_handle = mock_file()
            written_content = "".join(
                call.args[0] for call in file_handle.write.call_args_list
            )

            func_name = f"{async_func.__module__}.{async_func.__qualname__}"

            pattern = re.compile(
                rf"Async function '{re.escape(func_name)}' called by '.*' in .+:\d+\n"
                r"Arguments: 2, 3\n"
                r"Execution time: [\d\.]+s\n"
                r"Exception: ValueError\('Async exception'\)\n"
            )
            self.assertRegex(written_content, pattern)

        asyncio.run(test_async())

    @patch("monitor_call.open", new_callable=mock_open)
    def test_generator_function_with_timing_and_yielded_values(
        self, mock_file: Any
    ) -> None:
        """
        Test that a generator function is monitored correctly, including timing and yielded values.

        Parameters
        ----------
        mock_file : Any
            The mock object for the open function.
        """

        @monitor_call
        def gen_func(n: int) -> Generator[int, None, None]:
            for i in range(n):
                yield i

        gen = gen_func(3)
        result = list(gen)
        self.assertEqual(result, [0, 1, 2])

        mock_file.assert_called_with("monitor_log.txt", "a", encoding="utf-8")
        file_handle = mock_file()
        written_content = "".join(
            call.args[0] for call in file_handle.write.call_args_list
        )

        func_name = f"{gen_func.__module__}.{gen_func.__qualname__}"

        # Check initial generator creation
        pattern_initial = re.compile(
            rf"Generator function '{re.escape(func_name)}' called by '.*' in .+:\d+\n"
            r"Arguments: 3\n"
            r"Execution time: [\d\.]+s\n"
            r"Return value: <generator object.*>\n"
        )
        self.assertRegex(written_content, pattern_initial)

        # Check each yielded value
        for i in range(3):
            pattern_yield = re.compile(
                rf"Generator function '{re.escape(func_name)}' called by '.*' in .+:\d+\n"
                r"Arguments: 3\n"
                r"Execution time: [\d\.]+s\n"
                rf"Return value: {i}\n"
            )
            self.assertRegex(written_content, pattern_yield)

    @patch("monitor_call.open", new_callable=mock_open)
    def test_generator_function_with_exception(self, mock_file: Any) -> None:
        """
        Test that a generator function raising an exception during iteration is monitored correctly.

        Parameters
        ----------
        mock_file : Any
            The mock object for the open function.
        """

        @monitor_call
        def gen_func(n: int) -> Generator[int, None, None]:
            for i in range(n):
                if i == 2:
                    raise ValueError("Generator exception")
                yield i

        gen = gen_func(5)
        with self.assertRaises(ValueError):
            list(gen)

        mock_file.assert_called_with("monitor_log.txt", "a", encoding="utf-8")
        file_handle = mock_file()
        written_content = "".join(
            call.args[0] for call in file_handle.write.call_args_list
        )

        func_name = f"{gen_func.__module__}.{gen_func.__qualname__}"

        # Check exception during iteration
        pattern_exception = re.compile(
            rf"Generator function '{re.escape(func_name)}' called by '.*' in .+:\d+\n"
            r"Arguments: 5\n"
            r"Execution time: [\d\.]+s\n"
            r"Exception: ValueError\('Generator exception'\)\n"
        )
        self.assertRegex(written_content, pattern_exception)

    @patch("monitor_call.open", new_callable=mock_open)
    def test_instance_method_with_timing_and_return_value(self, mock_file: Any) -> None:
        """
        Test that an instance method is monitored correctly, including timing and return value.

        Parameters
        ----------
        mock_file : Any
            The mock object for the open function.
        """

        class MyClass:
            @monitor_call
            def instance_method(self, x: int) -> int:
                return x * 2

        obj = MyClass()
        result = obj.instance_method(5)
        self.assertEqual(result, 10)

        mock_file.assert_called_with("monitor_log.txt", "a", encoding="utf-8")
        file_handle = mock_file()
        func_name = f"{MyClass.instance_method.__module__}.{MyClass.instance_method.__qualname__}"
        written_content = "".join(
            call.args[0] for call in file_handle.write.call_args_list
        )

        pattern = re.compile(
            rf"Function '{re.escape(func_name)}' called by '.*' in .+:\d+\n"
            r"Arguments: 5\n"
            r"Execution time: [\d\.]+s\n"
            r"Return value: 10\n"
        )
        self.assertRegex(written_content, pattern)

    @patch("monitor_call.open", new_callable=mock_open)
    def test_instance_method_with_exception(self, mock_file: Any) -> None:
        """
        Test that an instance method raising an exception is monitored correctly.

        Parameters
        ----------
        mock_file : Any
            The mock object for the open function.
        """

        class MyClass:
            @monitor_call
            def instance_method(self, x: int) -> None:
                raise RuntimeError("Instance method exception")

        obj = MyClass()
        with self.assertRaises(RuntimeError):
            obj.instance_method(5)

        mock_file.assert_called_with("monitor_log.txt", "a", encoding="utf-8")
        file_handle = mock_file()
        func_name = f"{MyClass.instance_method.__module__}.{MyClass.instance_method.__qualname__}"
        written_content = "".join(
            call.args[0] for call in file_handle.write.call_args_list
        )

        pattern = re.compile(
            rf"Function '{re.escape(func_name)}' called by '.*' in .+:\d+\n"
            r"Arguments: 5\n"
            r"Execution time: [\d\.]+s\n"
            r"Exception: RuntimeError\('Instance method exception'\)\n"
        )
        self.assertRegex(written_content, pattern)

    @patch("monitor_call.open", new_callable=mock_open)
    def test_class_method_with_timing_and_return_value(self, mock_file: Any) -> None:
        """
        Test that a class method is monitored correctly, including timing and return value.

        Parameters
        ----------
        mock_file : Any
            The mock object for the open function.
        """

        class MyClass:
            @monitor_call
            @classmethod
            def class_method(cls, x: int) -> int:
                return x + 10

        result = MyClass.class_method(5)
        self.assertEqual(result, 15)

        mock_file.assert_called_with("monitor_log.txt", "a", encoding="utf-8")
        file_handle = mock_file()
        func_name = (
            f"{MyClass.class_method.__module__}.{MyClass.class_method.__qualname__}"
        )
        written_content = "".join(
            call.args[0] for call in file_handle.write.call_args_list
        )

        pattern = re.compile(
            rf"Function '{re.escape(func_name)}' called by '.*' in .+:\d+\n"
            r"Arguments: 5\n"
            r"Execution time: [\d\.]+s\n"
            r"Return value: 15\n"
        )
        self.assertRegex(written_content, pattern)

    @patch("monitor_call.open", new_callable=mock_open)
    def test_static_method_with_timing_and_return_value(self, mock_file: Any) -> None:
        """
        Test that a static method is monitored correctly, including timing and return value.

        Parameters
        ----------
        mock_file : Any
            The mock object for the open function.
        """

        class MyClass:
            @monitor_call
            @staticmethod
            def static_method(x: int) -> int:
                return x - 3

        result = MyClass.static_method(10)
        self.assertEqual(result, 7)

        mock_file.assert_called_with("monitor_log.txt", "a", encoding="utf-8")
        file_handle = mock_file()
        func_name = (
            f"{MyClass.static_method.__module__}.{MyClass.static_method.__qualname__}"
        )
        written_content = "".join(
            call.args[0] for call in file_handle.write.call_args_list
        )

        pattern = re.compile(
            rf"Function '{re.escape(func_name)}' called by '.*' in .+:\d+\n"
            r"Arguments: 10\n"
            r"Execution time: [\d\.]+s\n"
            r"Return value: 7\n"
        )
        self.assertRegex(written_content, pattern)

    @patch("monitor_call.open", new_callable=mock_open)
    def test_property_getter_with_timing_and_return_value(self, mock_file: Any) -> None:
        """
        Test that a property getter is monitored correctly, including timing and return value.
        """

        class MyClass:
            def __init__(self) -> None:
                self._value = 100

            @monitor_call
            @property
            def value(self) -> int:
                return self._value

        obj = MyClass()
        result = obj.value
        self.assertEqual(result, 100)

        mock_file.assert_called_with("monitor_log.txt", "a", encoding="utf-8")
        file_handle = mock_file()
        func_name = f"{MyClass.value.fget.__module__}.{MyClass.value.fget.__qualname__}"
        written_content = "".join(
            call.args[0] for call in file_handle.write.call_args_list
        )

        pattern = re.compile(
            rf"Function '{re.escape(func_name)}' called by '.*' in .+:\d+\n"
            r"Arguments:.*\n"
            r"Execution time: [\d\.]+s\n"
            r"Return value: 100\n"
        )
        self.assertRegex(written_content, pattern)


@patch("monitor_call.open", new_callable=mock_open)
def test_property_setter_with_timing_and_return_value(self, mock_file: Any) -> None:
    """
    Test that a property setter is monitored correctly, including timing.
    """

    class MyClass:
        def __init__(self) -> None:
            self._value = 0

        @monitor_call
        @property
        def value(self) -> int:
            return self._value

        @value.setter
        @monitor_call
        def value(self, val: int) -> None:
            self._value = val

    obj = MyClass()
    obj.value = 42
    self.assertEqual(obj.value, 42)

    # Ensure that open was called multiple times
    self.assertGreaterEqual(mock_file.call_count, 2)
    file_handle = mock_file()
    setter_name = f"{MyClass.value.fset.__module__}.{MyClass.value.fset.__qualname__}"
    getter_name = f"{MyClass.value.fget.__module__}.{MyClass.value.fget.__qualname__}"
    written_content = "".join(call.args[0] for call in file_handle.write.call_args_list)

    # Adjusted setter pattern
    pattern_setter = re.compile(
        rf"Function '{re.escape(setter_name)}' called by '.*' in .+:\d+\n"
        r"Arguments:.*\n"
        r"Execution time: [\d\.]+s\n"
        r"Return value: None\n"
    )
    self.assertRegex(written_content, pattern_setter)

    # Adjusted getter pattern
    pattern_getter = re.compile(
        rf"Function '{re.escape(getter_name)}' called by '.*' in .+:\d+\n"
        r"Arguments:.*\n"
        r"Execution time: [\d\.]+s\n"
        r"Return value: 42\n"
    )
    self.assertRegex(written_content, pattern_getter)

    @patch("monitor_call.open", new_callable=mock_open)
    def test_callable_instance_with_timing_and_return_value(
        self, mock_file: Any
    ) -> None:
        """
        Test that a callable instance is monitored correctly, including timing and return value.

        Parameters
        ----------
        mock_file : Any
            The mock object for the open function.
        """

        @monitor_call
        class CallableClass:
            def __init__(self, factor: int) -> None:
                self.factor = factor

            def __call__(self, x: int) -> int:
                return x * self.factor

        obj = CallableClass(3)
        result = obj(5)
        self.assertEqual(result, 15)

        mock_file.assert_called_with("monitor_log.txt", "a", encoding="utf-8")
        file_handle = mock_file()
        func_name = (
            f"{CallableClass.__call__.__module__}.{CallableClass.__call__.__qualname__}"
        )
        written_content = "".join(
            call.args[0] for call in file_handle.write.call_args_list
        )

        pattern = re.compile(
            rf"Function '{re.escape(func_name)}' called by '.*' in .+:\d+\n"
            r"Arguments: 5\n"
            r"Execution time: [\d\.]+s\n"
            r"Return value: 15\n"
        )
        self.assertRegex(written_content, pattern)

    @patch("monitor_call.open", new_callable=mock_open)
    def test_partial_function_with_timing_and_return_value(
        self, mock_file: Any
    ) -> None:
        """
        Test that a partial function is monitored correctly, including timing and return value.

        Parameters
        ----------
        mock_file : Any
            The mock object for the open function.
        """

        def multiply(a: int, b: int) -> int:
            return a * b

        partial_multiply = functools.partial(multiply, 2)
        monitored_partial_multiply = monitor_call(partial_multiply)

        result = monitored_partial_multiply(5)
        self.assertEqual(result, 10)

        mock_file.assert_called_with("monitor_log.txt", "a", encoding="utf-8")
        file_handle = mock_file()
        func_name = f"{multiply.__module__}.{multiply.__qualname__}"
        written_content = "".join(
            call.args[0] for call in file_handle.write.call_args_list
        )

        pattern = re.compile(
            rf"Function '{re.escape(func_name)}' called by '.*' in .+:\d+\n"
            r"Arguments: 2, 5\n"
            r"Execution time: [\d\.]+s\n"
            r"Return value: 10\n"
        )
        self.assertRegex(written_content, pattern)

    @patch("monitor_call.open", new_callable=mock_open)
    def test_nested_decorated_functions(self, mock_file: Any) -> None:
        """
        Test that nested decorated functions are monitored correctly.

        Parameters
        ----------
        mock_file : Any
            The mock object for the open function.
        """

        @monitor_call
        def outer(a: int) -> int:
            return inner(a * 2)

        @monitor_call
        def inner(b: int) -> int:
            return b + 5

        result = outer(3)
        self.assertEqual(result, 11)

        # Ensure that open was called multiple times
        self.assertGreaterEqual(mock_file.call_count, 2)
        file_handle = mock_file()
        outer_name = f"{outer.__module__}.{outer.__qualname__}"
        inner_name = f"{inner.__module__}.{inner.__qualname__}"
        written_content = "".join(
            call.args[0] for call in file_handle.write.call_args_list
        )

        # Check outer function log
        pattern_outer = re.compile(
            rf"Function '{re.escape(outer_name)}' called by '.*' in .+:\d+\n"
            r"Arguments: 3\n"
            r"Execution time: [\d\.]+s\n"
            r"Return value: 11\n"
        )
        self.assertRegex(written_content, pattern_outer)

        # Check inner function log
        pattern_inner = re.compile(
            rf"Function '{re.escape(inner_name)}' called by 'outer' in .+:\d+\n"
            r"Arguments: 6\n"
            r"Execution time: [\d\.]+s\n"
            r"Return value: 11\n"
        )
        self.assertRegex(written_content, pattern_inner)

    @patch("monitor_call.open", new_callable=mock_open)
    def test_multiple_calls_to_same_function(self, mock_file: Any) -> None:
        """
        Test that multiple calls to the same function are monitored correctly.

        Parameters
        ----------
        mock_file : Any
            The mock object for the open function.
        """

        @monitor_call
        def add(a: int, b: int) -> int:
            return a + b

        result1 = add(1, 2)
        result2 = add(3, 4)
        self.assertEqual(result1, 3)
        self.assertEqual(result2, 7)

        # Ensure that open was called multiple times
        self.assertGreaterEqual(mock_file.call_count, 2)
        file_handle = mock_file()
        func_name = f"{add.__module__}.{add.__qualname__}"
        written_content = "".join(
            call.args[0] for call in file_handle.write.call_args_list
        )

        pattern1 = re.compile(
            rf"Function '{re.escape(func_name)}' called by '.*' in .+:\d+\n"
            r"Arguments: 1, 2\n"
            r"Execution time: [\d\.]+s\n"
            r"Return value: 3\n"
        )
        pattern2 = re.compile(
            rf"Function '{re.escape(func_name)}' called by '.*' in .+:\d+\n"
            r"Arguments: 3, 4\n"
            r"Execution time: [\d\.]+s\n"
            r"Return value: 7\n"
        )
        self.assertRegex(written_content, pattern1)
        self.assertRegex(written_content, pattern2)


if __name__ == "__main__":
    unittest.main()
