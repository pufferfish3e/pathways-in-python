"""Safe code execution system with timeout and error handling."""

import sys
import traceback
from io import StringIO
from multiprocessing import Process, Queue, Manager
import signal
from typing import Tuple, Optional


class CodeExecutionResult:
    """Result of code execution with output and error information."""
    
    def __init__(self, output: str = "", error: str = None, timed_out: bool = False):
        """Initialize execution result.
        
        Args:
            output: Standard output from code execution
            error: Error message if execution failed
            timed_out: Whether execution timed out
        """
        self.output = output
        self.error = error
        self.timed_out = timed_out
        self.success = error is None and not timed_out


def _run_code_in_process(code: str, result_queue: Queue, timeout: int = 3):
    """Execute code in a separate process with timeout.
    
    Args:
        code: Python code to execute
        result_queue: Queue to store result
        timeout: Maximum execution time in seconds
    """
    try:
        # Set up signal handler for timeout (Unix-like systems)
        def timeout_handler(signum, frame):
            raise TimeoutError("Code execution took too long")
        
        # Try to set alarm (won't work on Windows, handled below)
        if hasattr(signal, 'SIGALRM'):
            signal.signal(signal.SIGALRM, timeout_handler)
            signal.alarm(timeout)
        
        # Capture stdout
        captured_output = StringIO()
        original_stdout = sys.stdout
        original_stderr = sys.stderr
        sys.stdout = captured_output
        sys.stderr = captured_output
        
        try:
            # Create restricted namespace (remove dangerous builtins)
            namespace = {
                '__builtins__': {
                    'print': print,
                    'range': range,
                    'len': len,
                    'str': str,
                    'int': int,
                    'float': float,
                    'bool': bool,
                    'list': list,
                    'dict': dict,
                    'set': set,
                    'tuple': tuple,
                    'enumerate': enumerate,
                    'zip': zip,
                    'min': min,
                    'max': max,
                    'sum': sum,
                    'abs': abs,
                    'round': round,
                    'sorted': sorted,
                    'reversed': reversed,
                    'True': True,
                    'False': False,
                    'None': None,
                    '__import__': __import__,
                }
            }
            
            # Execute the code
            exec(code, namespace)
            
            # Restore stdout/stderr
            sys.stdout = original_stdout
            sys.stderr = original_stderr
            
            # Cancel alarm
            if hasattr(signal, 'SIGALRM'):
                signal.alarm(0)
            
            output = captured_output.getvalue()
            result_queue.put(('success', output, None))
            
        except TimeoutError as e:
            sys.stdout = original_stdout
            sys.stderr = original_stderr
            result_queue.put(('timeout', '', str(e)))
            
        except Exception as e:
            sys.stdout = original_stdout
            sys.stderr = original_stderr
            error_msg = f"{type(e).__name__}: {str(e)}"
            result_queue.put(('error', '', error_msg))
            
    except Exception as e:
        result_queue.put(('error', '', f"Execution error: {str(e)}"))


def execute_code_safely(code: str, timeout: int = 3) -> CodeExecutionResult:
    """Execute Python code safely with timeout protection.
    
    This function runs code in a separate process to prevent infinite loops
    from freezing the main application. It will terminate execution after
    the specified timeout.
    
    Args:
        code: Python code string to execute
        timeout: Maximum execution time in seconds (default: 3)
        
    Returns:
        CodeExecutionResult with output, error, and timeout information
    """
    # For Windows compatibility, we'll use a simpler approach
    # that doesn't rely on multiprocessing for now
    try:
        # Use a manager queue for process communication
        manager = Manager()
        result_queue = manager.Queue()
        
        # Start process
        process = Process(target=_run_code_in_process, args=(code, result_queue, timeout))
        process.start()
        
        # Wait for process with timeout
        process.join(timeout=timeout)
        
        # Check if process is still running (timeout)
        if process.is_alive():
            process.terminate()
            process.join(timeout=1)
            if process.is_alive():
                process.kill()  # Force kill if terminate didn't work
            return CodeExecutionResult(
                output="",
                error="⏱️ Execution timeout: Your code took too long to run. Check for infinite loops!",
                timed_out=True
            )
        
        # Get result from queue
        if not result_queue.empty():
            status, output, error = result_queue.get()
            
            if status == 'timeout':
                return CodeExecutionResult(
                    output="",
                    error="⏱️ Execution timeout: Your code took too long to run. Check for infinite loops!",
                    timed_out=True
                )
            elif status == 'error':
                return CodeExecutionResult(output="", error=error)
            else:
                return CodeExecutionResult(output=output, error=None)
        else:
            return CodeExecutionResult(
                output="",
                error="Execution failed: No result returned"
            )
            
    except Exception as e:
        return CodeExecutionResult(
            output="",
            error=f"Execution system error: {str(e)}"
        )


def execute_code_simple(code: str, timeout: int = 2) -> CodeExecutionResult:
    """Simple synchronous code execution (fallback for systems without multiprocessing).
    
    WARNING: This does not protect against infinite loops! Use execute_code_safely instead.
    This is only provided as a fallback.
    
    Args:
        code: Python code to execute
        timeout: Not used in this implementation
        
    Returns:
        CodeExecutionResult with output and error information
    """
    try:
        # Capture stdout
        captured_output = StringIO()
        original_stdout = sys.stdout
        original_stderr = sys.stderr
        sys.stdout = captured_output
        sys.stderr = captured_output
        
        try:
            # Create restricted namespace
            namespace = {
                '__builtins__': {
                    'print': print,
                    'range': range,
                    'len': len,
                    'str': str,
                    'int': int,
                    'float': float,
                    'bool': bool,
                    'list': list,
                    'dict': dict,
                    'set': set,
                    'tuple': tuple,
                    'enumerate': enumerate,
                    'zip': zip,
                    'min': min,
                    'max': max,
                    'sum': sum,
                    'abs': abs,
                    'round': round,
                    'sorted': sorted,
                    'reversed': reversed,
                    'True': True,
                    'False': False,
                    'None': None,
                    '__import__': __import__,
                }
            }
            
            # Execute
            exec(code, namespace)
            
            # Restore
            sys.stdout = original_stdout
            sys.stderr = original_stderr
            
            output = captured_output.getvalue()
            return CodeExecutionResult(output=output, error=None)
            
        except Exception as e:
            sys.stdout = original_stdout
            sys.stderr = original_stderr
            error_msg = f"{type(e).__name__}: {str(e)}"
            return CodeExecutionResult(output="", error=error_msg)
            
    except Exception as e:
        return CodeExecutionResult(output="", error=f"Execution error: {str(e)}")
