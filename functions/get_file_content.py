import os
from google.genai import types
from functions.config import MAX_FILE_CHARS


def get_file_content(working_directory, file_path):
    try:
        # Build absolute paths
        full_path = os.path.join(working_directory, file_path)
        abs_working = os.path.abspath(working_directory)
        abs_target = os.path.abspath(full_path)

        # Security: must stay inside working_directory
        if not abs_target.startswith(abs_working):
            return f'Error: Cannot read "{file_path}" as it is outside the permitted working directory'

        # Must be a regular file
        if not os.path.isfile(abs_target):
            return f'Error: File not found or is not a regular file: "{file_path}"'

        # Read file content
        with open(abs_target, "r", encoding="utf-8") as f:
            content = f.read()

        # Truncate if too long
        if len(content) > MAX_FILE_CHARS:
            content = (
                content[:MAX_FILE_CHARS]
                + f'[...File "{file_path}" truncated at {MAX_FILE_CHARS} characters]'
            )

        return content

    except Exception as e:
        return f"Error: {e}"

schema_get_file_content = types.FunctionDeclaration(
    name="get_file_content",
    description="Reads the contents of a file within the working directory, truncating long files.",
    parameters=types.Schema(
        type=types.Type.OBJECT,
        properties={
            "file_path": types.Schema(
                type=types.Type.STRING,
                description="Path to the file to read, relative to the working directory.",
            ),
        },
    ),
)
