import os
import sys
from dotenv import load_dotenv
from google import genai
from google.genai import types

from functions.get_files_info import get_files_info, schema_get_files_info
from functions.get_file_content import get_file_content, schema_get_file_content
from functions.run_python_file import run_python_file, schema_run_python_file
from functions.write_file import write_file, schema_write_file


system_prompt = """
You are a helpful AI coding agent.

When a user asks a question or makes a request, make a function call plan. You can perform the following operations:

- List files and directories
- Read file contents
- Execute Python files with optional arguments
- Write or overwrite files

All paths you provide should be relative to the working directory. You do not need to specify the working directory in your function calls as it is automatically injected for security reasons.
"""


def call_function(function_call_part, verbose: bool = False) -> types.Content:
    function_name = function_call_part.name
    function_args = dict(function_call_part.args or {})

    if verbose:
        print(f"Calling function: {function_name}({function_args})")
    else:
        print(f" - Calling function: {function_name}")

    function_map = {
        "get_files_info": get_files_info,
        "get_file_content": get_file_content,
        "run_python_file": run_python_file,
        "write_file": write_file,
    }

    if function_name not in function_map:
        return types.Content(
            role="tool",
            parts=[
                types.Part.from_function_response(
                    name=function_name,
                    response={"error": f"Unknown function: {function_name}"},
                )
            ],
        )

    # LLM never controls the working directory
    function_args["working_directory"] = "./calculator"

    function_result = function_map[function_name](**function_args)

    return types.Content(
        role="tool",
        parts=[
            types.Part.from_function_response(
                name=function_name,
                response={"result": function_result},
            )
        ],
    )


# --------- main program ---------

load_dotenv()
api_key = os.environ.get("GEMINI_API_KEY")

if len(sys.argv) < 2:
    print("Error: No prompt provided.")
    sys.exit(1)

user_prompt = sys.argv[1]
verbose = "--verbose" in sys.argv[2:]

client = genai.Client(api_key=api_key)

available_functions = types.Tool(
    function_declarations=[
        schema_get_files_info,
        schema_get_file_content,
        schema_run_python_file,
        schema_write_file,
    ]
)

if verbose:
    print(f"User prompt: {user_prompt}")

# Conversation history
messages: list[types.Content] = [
    types.Content(role="user", parts=[types.Part(text=user_prompt)]),
]

model_name = "gemini-2.0-flash-001"
max_iterations = 20

try:
    for _ in range(max_iterations):
        response = client.models.generate_content(
            model=model_name,
            contents=messages,
            config=types.GenerateContentConfig(
                tools=[available_functions],
                system_instruction=system_prompt,
            ),
        )

        # Add model's content (its "I want to call X..." message) to the conversation
        if response.candidates:
            for candidate in response.candidates:
                if candidate.content is not None:
                    messages.append(candidate.content)

        # Verbose token usage each iteration
        if verbose and response.usage_metadata is not None:
            print(f"Prompt tokens: {response.usage_metadata.prompt_token_count}")
            print(f"Response tokens: {response.usage_metadata.candidates_token_count}")

        # If the model asked to call tools, do that
        if getattr(response, "function_calls", None):
            for function_call_part in response.function_calls:
                function_call_result = call_function(function_call_part, verbose=verbose)

                parts = function_call_result.parts
                if not parts or not getattr(parts[0], "function_response", None):
                    raise RuntimeError("Function call result missing function_response")

                result_dict = parts[0].function_response.response

                if verbose:
                    print(f"-> {result_dict}")

                # Feed tool result back into conversation as a new user message
                messages.append(
                    types.Content(
                        role="user",
                        parts=[types.Part(text=str(result_dict))],
                    )
                )

            # Go to next iteration with updated messages
            continue

        # If no function calls, check for final text and finish
        if response.text:
            print("Final response:")
            print(response.text)
            break
        else:
            print("No text response from model.")
            break
    else:
        # Hit max_iterations without a final answer
        print("Reached maximum number of iterations without final response.")
except Exception as e:
    print(f"Error during agent run: {e}")
    sys.exit(1)
