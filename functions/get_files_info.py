import os
from google.genai import types #type: ignore

# Directory is treated as a relative path within the working_directory.
def get_files_info(working_directory: str, directory=".") -> str:
    abs_working_dir = os.path.abspath(working_directory)
    abs_target_dir = os.path.abspath(os.path.join(working_directory, directory))

    if not abs_target_dir.startswith(abs_working_dir):
        return f'Error: Cannot list {directory} as it is outside the permitted working directory\n'
    if not os.path.isdir(abs_target_dir):
        return f'Error: {directory} is not a directory\n'

    try:
        files_info = []
        for filename in os.listdir(abs_target_dir):
            filepath = os.path.join(abs_target_dir, filename)
            file_size = 0
            is_dir = os.path.isdir(filepath)
            file_size = os.path.getsize(filepath)
            files_info.append(
                f"- {filename}: file_size={file_size} bytes, is_dir={is_dir}"
            )
        return "\n".join(files_info)
    
    except Exception as e:
        return f"Error getting file info: {e}"

#genai schema for get_files_info
schema_get_files_info = types.FunctionDeclaration(
    name="get_files_info",
    description="Lists files in the specified directory along with their sizes, constrained to the working directory.",
    parameters=types.Schema(
        type=types.Type.OBJECT,
        properties={
            "directory": types.Schema(
                type=types.Type.STRING,
                description="The directory to list files from, relative to the working directory. If not provided, lists files in the working directory itself.",
            ),
        },
    ),
)