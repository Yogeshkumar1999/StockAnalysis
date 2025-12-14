"""Timing decorator for performance monitoring."""
import inspect
import logging
import time
from functools import wraps
from typing import Any, Awaitable, Callable, TypeVar, Union

logger = logging.getLogger(__name__)

F = TypeVar("F", bound=Callable[..., Union[Awaitable, object]])
R = TypeVar("R")


def timed(
    is_log_arg_values: bool = False,
    is_log_response: bool = False
) -> Callable[[F], F]:
    """
    Decorator to time function execution and log results.

    Args:
        is_log_arg_values: If True, logs function arguments.
        is_log_response: If True, logs function return value.

    Returns:
        Decorated function with timing and logging.
    """
    def outer(func: F) -> F:
        function_path = f"{func.__module__}.{func.__qualname__}"

        def _log_start() -> None:
            logger.info("%s started", function_path)

        def _log_response(result: R) -> None:
            if is_log_response and result is not None:
                # Truncate long responses
                result_str = repr(result)
                if len(result_str) > 500:
                    result_str = result_str[:500] + "..."
                logger.info(f"[{function_path}] RESPONSE ➜ {result_str}")

        def _log_error(exc: Exception) -> None:
            logger.error(f"[{function_path}] ERROR ➜ {exc}")

        def _log_end(elapsed: float) -> None:
            logger.info(
                f"{function_path} completed elapsed_time={elapsed:.4f}s"
            )

        def _log_args(args: tuple[Any, ...], kwargs: dict[str, Any]) -> None:
            if is_log_arg_values:
                # Truncate long args
                args_str = repr(args)
                kwargs_str = repr(kwargs)
                if len(args_str) > 200:
                    args_str = args_str[:200] + "..."
                if len(kwargs_str) > 200:
                    kwargs_str = kwargs_str[:200] + "..."
                logger.info(f"[{function_path}] ARGS = {args_str}, KWARGS = {kwargs_str}")

        if inspect.iscoroutinefunction(func):
            @wraps(func)
            async def inner(*args, **kwargs):
                _log_start()
                start = time.time()
                try:
                    result = await func(*args, **kwargs)
                    _log_response(result)
                    return result
                except Exception as e:
                    _log_error(e)
                    raise
                finally:
                    elapsed = time.time() - start
                    _log_end(elapsed)
                    _log_args(args, kwargs)
        else:
            @wraps(func)
            def inner(*args, **kwargs):
                _log_start()
                start = time.time()
                try:
                    result = func(*args, **kwargs)
                    _log_response(result)
                    return result
                except Exception as e:
                    _log_error(e)
                    raise
                finally:
                    elapsed = time.time() - start
                    _log_end(elapsed)
                    _log_args(args, kwargs)

        return inner

    return outer

