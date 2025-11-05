import os
import subprocess
import sys
from google.genai import types

def run_python_file(working_directory, file_path, args=[]):
    try:
        # Build absolute paths
        full_path = os.path.join(working_directory, file_path)
        abs_working = os.path.abspath(working_directory)
        abs_target = os.path.abspath(full_path)

        # Security: must stay inside working_directory
        if not abs_target.startswith(abs_working):
            return f'Error: Cannot execute "{file_path}" as it is outside the permitted working directory'

        # File must exist
        if not os.path.isfile(abs_target):
            return f'Error: File "{file_path}" not found.'

        # Must be a Python file
        if not file_path.endswith(".py"):
            return f'Error: "{file_path}" is not a Python file.'

        # Build command: use sys.executable to use current Python
        cmd = [sys.executable, file_path, *args]

        completed = subprocess.run(
            cmd,
            cwd=working_directory,
            capture_output=True,
            text=True,
            timeout=30,
        )

        parts = []

        if completed.stdout:
            parts.append("STDOUT:\n" + completed.stdout.strip())

        if completed.stderr:
            parts.append("STDERR:\n" + completed.stderr.strip())

        if completed.returncode != 0:
            parts.append(f"Process exited with code {completed.returncode}")

        if not parts:
            return "No output produced."

        return "\n".join(parts)

    except Exception as e:
        return f"Error: executing Python file: {e}"

schema_run_python_file = types.FunctionDeclaration(
    name="run_python_file",
    description="Executes a Python file in the working directory and returns its output.",
    parameters=types.Schema(
        type=types.Type.OBJECT,
        properties={
            "file_path": types.Schema(
                type=types.Type.STRING,
                description="Path of the Python file to execute, relative to the working directory.",
            ),
            "args": types.Schema(
                type=types.Type.ARRAY,
                description="Optional list of string arguments to pass to the Python file.",
                items=types.Schema(type=types.Type.STRING),
            ),
        },
    ),
)
