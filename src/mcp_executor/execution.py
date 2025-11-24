import sys
import io
import os
import base64
import contextlib
import subprocess
from typing import Optional, Dict, Any, List, Tuple


class CodeExecutionLayer:
    def __init__(self, work_dir: str = None):
        # If no work_dir is provided, use the workspace directory in the project root
        if work_dir is None:
            # Get the directory where this file is located (src/mcp_executor/)
            current_dir = os.path.dirname(os.path.abspath(__file__))
            # Go up two levels to get to the project root
            project_root = os.path.dirname(os.path.dirname(current_dir))
            # Set workspace to project_root/workspace
            work_dir = os.path.join(project_root, "workspace")

        self.work_dir = os.path.abspath(work_dir)
        os.makedirs(self.work_dir, exist_ok=True)
        # Persistent dictionary to hold global variables across executions
        self.globals: Dict[str, Any] = {}

    def _get_safe_path(self, path: str) -> str:
        """
        Resolve a path and ensure it is within the workspace directory.
        """
        # Handle absolute paths that might be trying to escape
        if os.path.isabs(path):
            # If it's absolute, check if it starts with work_dir
            safe_path = os.path.abspath(path)
        else:
            # If relative, join with work_dir
            safe_path = os.path.abspath(os.path.join(self.work_dir, path))

        if not safe_path.startswith(self.work_dir):
            raise ValueError(f"Access denied: Path '{path}' is outside the workspace.")
        return safe_path

    def execute_python(self, code: str) -> Tuple[str, List[bytes]]:
        """
        Execute a Python code snippet in a stateful environment and return the output and any generated plots.

        Args:
            code: The Python code to execute.

        Returns:
            A tuple containing:
            - The combined stdout and stderr (str).
            - A list of PNG images as bytes (List[bytes]).
        """
        # Capture stdout and stderr
        stdout_buffer = io.StringIO()
        stderr_buffer = io.StringIO()
        images = []

        try:
            with (
                contextlib.redirect_stdout(stdout_buffer),
                contextlib.redirect_stderr(stderr_buffer),
            ):
                # Force matplotlib backend to Agg to avoid GUI issues
                # We do this inside the try block so we don't crash if matplotlib isn't installed
                try:
                    import matplotlib

                    matplotlib.use("Agg")
                    import matplotlib.pyplot as plt
                except ImportError:
                    pass

                # Execute the code using the persistent globals dictionary
                exec(code, self.globals)

                # Check for matplotlib plots
                # We import pyplot again to check the state (it's a singleton)
                try:
                    import matplotlib.pyplot as plt

                    fignums = plt.get_fignums()
                    # print(f"DEBUG: fignums={fignums}", file=stderr_buffer)
                    if fignums:
                        # Save plot to buffer
                        buf = io.BytesIO()
                        plt.savefig(buf, format="png")
                        buf.seek(0)
                        img_bytes = buf.read()
                        images.append(img_bytes)
                        plt.close()  # Clear the plot
                except ImportError:
                    pass

        except Exception as e:
            # If an exception occurs, print it to the stderr buffer
            print(f"Traceback (most recent call last):\n  {e}", file=stderr_buffer)

        output = stdout_buffer.getvalue()
        stderr_output = stderr_buffer.getvalue()

        if stderr_output:
            output += f"\nStderr:\n{stderr_output}"

        return output, images

    def install_package(self, package_name: str) -> str:
        """
        Install a Python package using uv.
        """
        try:
            # Use uv pip install to install the package into the current environment
            # We assume 'uv' is in the PATH
            result = subprocess.run(
                ["uv", "pip", "install", package_name], capture_output=True, text=True, timeout=120
            )

            output = result.stdout
            if result.stderr:
                output += f"\nStderr:\n{result.stderr}"

            return output
        except subprocess.TimeoutExpired:
            return "Error: Installation timed out."
        except Exception as e:
            return f"Error installing package: {str(e)}"

    def read_file(self, path: str) -> str:
        """Read content from a file in the workspace."""
        safe_path = self._get_safe_path(path)
        with open(safe_path, "r", encoding="utf-8") as f:
            return f.read()

    def write_file(self, path: str, content: str) -> str:
        """Write content to a file in the workspace."""
        safe_path = self._get_safe_path(path)
        with open(safe_path, "w", encoding="utf-8") as f:
            f.write(content)
        return f"Successfully wrote to {path}"

    def list_files(self, path: str = ".") -> str:
        """List files in a directory within the workspace."""
        safe_path = self._get_safe_path(path)
        if not os.path.exists(safe_path):
            return "Directory not found."

        files = os.listdir(safe_path)
        return "\n".join(files) if files else "(empty directory)"
