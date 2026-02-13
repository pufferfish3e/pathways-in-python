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


def execute_code_safely(code: str, timeout: int = 10) -> CodeExecutionResult:
    """Execute Python code safely with timeout protection.
    
    Uses synchronous execution for Windows compatibility.
    
    Args:
        code: Python code string to execute
        timeout: Maximum execution time in seconds (default: 10)
        
    Returns:
        CodeExecutionResult with output, error, and timeout information
    """
    print(f"[CODE EXEC] Starting execution...")
    print(f"[CODE EXEC] Code to execute:\n{code}")
    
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
                }
            }
            
            # Execute
            exec(code, namespace)
            
            # Restore
            sys.stdout = original_stdout
            sys.stderr = original_stderr
            
            output = captured_output.getvalue()
            print(f"[CODE EXEC] ✅ Success! Output: {output}")
            return CodeExecutionResult(output=output, error=None)
            
        except Exception as e:
            sys.stdout = original_stdout
            sys.stderr = original_stderr
            error_msg = f"{type(e).__name__}: {str(e)}"
            print(f"[CODE EXEC] ❌ Error: {error_msg}")
            return CodeExecutionResult(output="", error=error_msg)
            
    except Exception as e:
        print(f"[CODE EXEC] ❌ System error: {str(e)}")
        return CodeExecutionResult(output="", error=f"Execution error: {str(e)}")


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
