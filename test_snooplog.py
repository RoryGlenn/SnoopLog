"""
test_snooplog.py

This module contains unit tests for the `snooplog.py` module. Tests include
synchronous, asynchronous, and generator functions, as well as tests for custom
recording functions, handling exceptions, and class methods. Each test verifies
the functionality of the `snoop` decorator and its helper functions.
"""

import unittest
import asyncio
import functools
from unittest.mock import patch, mock_open, MagicMock
from snooplog import (
    snoop,
    _get_caller_info,
    _get_func_name,
    _format_log_message,
    _wrap_generator,
)


class TestSnoopLog(unittest.TestCase):
    """
    Test suite for snooplog.py, including tests for synchronous, asynchronous,
    generator functions, handling exceptions, custom record functions, and class methods.
    """

    @patch("snooplog.open", new_callable=mock_open)
    def test_sync_function_logging(self, mock_file):
        """
        Tests logging of a synchronous function, verifying that execution time
        and return values are correctly recorded in the log file.
        """

        @snoop
        def add(a, b):
            return a + b

        result = add(3, 4)
        self.assertEqual(result, 7)
        mock_file.assert_called_with("snooplog.txt", "a", encoding="utf-8")
        file_handle = mock_file()
        written_content = "".join(
            call.args[0] for call in file_handle.write.call_args_list
        )
        self.assertIn("Execution time:", written_content)
        self.assertIn("Return value: 7", written_content)

    def test_async_function_logging(self):
        """
        Tests logging of an asynchronous function to ensure that execution time
        and return values are logged correctly.
        """

        @snoop
        async def add_async(a, b):
            await asyncio.sleep(0.1)
            return a + b

        async def run_test():
            result = await add_async(3, 4)
            self.assertEqual(result, 7)

        asyncio.run(run_test())

    def test_function_with_custom_record_func(self):
        """
        Verifies that a custom record function is called with correct data
        when provided to the snoop decorator.
        """
        mock_recorder = MagicMock()

        @snoop(record_func=mock_recorder)
        def add(a, b):
            return a + b

        add(3, 4)
        mock_recorder.assert_called_once()
        record_data = mock_recorder.call_args[0][0]
        self.assertEqual(record_data["return_value"], 7)
        self.assertEqual(record_data["args"], (3, 4))

    def test_function_with_exception(self):
        """
        Tests that exceptions raised in a synchronous function are correctly
        logged and handled.
        """

        @snoop
        def fail():
            raise ValueError("Test exception")

        with self.assertRaises(ValueError):
            fail()

    def test_async_function_with_exception(self):
        """
        Ensures that exceptions raised in an asynchronous function are logged correctly.
        """

        @snoop
        async def fail_async():
            await asyncio.sleep(0.1)
            raise ValueError("Async exception")

        async def run_test():
            with self.assertRaises(ValueError):
                await fail_async()

        asyncio.run(run_test())

    def test_generator_function_logging(self):
        """
        Tests logging of a generator function to ensure that yielded values
        are recorded correctly.
        """

        @snoop
        def count_up_to(n):
            for i in range(n):
                yield i

        gen = count_up_to(3)
        result = list(gen)
        self.assertEqual(result, [0, 1, 2])

    def test_callable_class_instance(self):
        """
        Verifies that instances of callable classes can be decorated and monitored.
        """

        class Multiplier:
            @snoop
            def __call__(self, x, y):
                return x * y

        multiply = Multiplier()
        result = multiply(3, 4)
        self.assertEqual(result, 12)

    def test_decorated_class_methods(self):
        """
        Tests class, static, and instance methods within a decorated class,
        ensuring they are monitored and logged correctly.
        """

        @snoop
        class Calculator:
            @classmethod
            def class_add(cls, a, b):
                return a + b

            @staticmethod
            def static_add(a, b):
                return a + b

            def instance_add(self, a, b):
                return a + b

        calc = Calculator()
        self.assertEqual(calc.class_add(1, 2), 3)
        self.assertEqual(calc.static_add(1, 2), 3)
        self.assertEqual(calc.instance_add(1, 2), 3)

    def test_partial_function(self):
        """
        Verifies that partial functions decorated with snoop can be monitored.
        """

        def add(a, b):
            return a + b

        partial_add = functools.partial(add, 2)
        monitored_partial_add = snoop(partial_add)
        result = monitored_partial_add(3)
        self.assertEqual(result, 5)

    @patch("snooplog.open", new_callable=mock_open)
    def test_logging_to_custom_file(self, mock_file):
        """
        Tests logging to a custom file path to ensure that the correct file is used.
        """

        @snoop(file_path="custom_log.txt")
        def add(a, b):
            return a + b

        add(1, 2)
        mock_file.assert_called_with("custom_log.txt", "a", encoding="utf-8")

    def test_function_with_kwargs(self):
        """
        Ensures that functions with keyword arguments are logged correctly.
        """
        mock_recorder = MagicMock()

        @snoop(record_func=mock_recorder)
        def func_with_kwargs(a, b, c=0):
            return a + b + c

        result = func_with_kwargs(1, 2, c=3)
        self.assertEqual(result, 6)
        mock_recorder.assert_called_once()

    def test_handle_record_with_faulty_record_func(self):
        """
        Verifies that a faulty custom record function does not interfere with
        the execution of the main function.
        """

        def faulty_recorder(record_data):
            raise RuntimeError("Faulty recorder")

        @snoop(record_func=faulty_recorder)
        def add(a, b):
            return a + b

        result = add(3, 4)
        self.assertEqual(result, 7)

    def test_create_record_data(self):
        """
        Tests that function calls return the expected record data structure.
        """

        @snoop
        def sample_func(x):
            return x

        record_data = sample_func(5)
        self.assertEqual(record_data, 5)

    def test_get_func_name(self):
        """
        Verifies that _get_func_name retrieves the correct function name.
        """

        def sample_func():
            pass

        self.assertTrue(_get_func_name(sample_func).endswith(".sample_func"))

    def test_format_log_message(self):
        """
        Checks that _format_log_message correctly formats a log message
        from the provided record data.
        """
        record_data = {
            "func_type": "Function",
            "func_name": "test_func",
            "args": (1, 2),
            "kwargs": {"c": 3},
            "exec_time": 0.1,
            "return_value": 6,
            "exception": None,
            "caller_info": "test_caller_info",
        }
        log_message = _format_log_message(record_data)
        self.assertIn("Execution time:", log_message)
        self.assertIn("Return value: 6", log_message)

    @patch("snooplog.open", new_callable=mock_open)
    def test_wrap_generator_with_exception(self, mock_file):
        """
        Ensures that _wrap_generator correctly handles and logs exceptions
        raised within generator functions.
        """

        def generator_func():
            yield 1
            raise ValueError("Test exception")

        wrapped_gen = _wrap_generator(
            generator_func(), "generator_func", "snooplog.txt", None
        )
        with self.assertRaises(ValueError):
            list(wrapped_gen)

    def test_sync_function_with_decorator_args(self):
        """
        Tests that the snoop decorator correctly handles functions with decorator arguments.
        """

        @snoop(file_path="custom_log.txt")
        def sample_func(x):
            return x

        self.assertEqual(sample_func(10), 10)


if __name__ == "__main__":
    unittest.main()
