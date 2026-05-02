import os

def read_file_content(file_path: str, encoding: str = 'utf-8') -> str:
    """
    Reads the entire content of a specified file.

    This function attempts to open and read a file at the given path using
    the specified character encoding. It includes robust error handling for
    common file system issues.

    Args:
        file_path (str): The absolute or relative path to the file to be read.
        encoding (str): The character encoding to use when reading the file.
                        Defaults to 'utf-8'.

    Returns:
        str: The complete content of the file as a single string.
             Returns an empty string if the file exists but is empty.

    Raises:
        FileNotFoundError: If the `file_path` does not point to an existing file.
        IsADirectoryError: If the `file_path` points to a directory instead of a file.
        PermissionError: If the user does not have sufficient permissions to read the file.
        UnicodeDecodeError: If the file cannot be decoded using the specified `encoding`.
                            This typically occurs when the file's actual encoding
                            differs from the one provided.
        IOError: For any other general input/output related errors that occur
                 during the file reading process.
    """
    if not isinstance(file_path, str):
        raise TypeError(f"Expected file_path to be a string, but got {type(file_path).__name__}")

    # Check if the path exists
    if not os.path.exists(file_path):
        raise FileNotFoundError(f"File not found: '{file_path}'")

    # Check if the path points to a directory
    if os.path.isdir(file_path):
        raise IsADirectoryError(f"Path is a directory, not a file: '{file_path}'")

    try:
        with open(file_path, 'r', encoding=encoding) as f:
            content = f.read()
        return content
    except PermissionError as e:
        raise PermissionError(
            f"Permission denied: Cannot read file '{file_path}'. "
            "Please check file permissions."
        ) from e
    except UnicodeDecodeError as e:
        raise UnicodeDecodeError(
            f"Failed to decode file '{file_path}' with encoding '{encoding}'. "
            "The file might be in a different encoding (e.g., 'latin-1', 'cp1252'). "
            f"Decoding error: {e}"
        ) from e
    except IOError as e:
        # Catch other potential I/O errors (e.g., disk full, hardware issues, etc.)
        raise IOError(
            f"An unexpected I/O error occurred while reading file '{file_path}'. "
            f"Details: {e}"
        ) from e