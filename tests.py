from functions.run_python_file import run_python_file
from functions.get_files_info import get_files_info


def test():
    result = run_python_file("calculator", "main.py")
    print(result)

    result = run_python_file("calculator", "tests.py")
    print(result)

    result = run_python_file("calculator", "../main.py")
    print(result)

    result = run_python_file("calculator", "nonexistent.py")
    print(result)

    result = run_python_file("calculator", "nonexistent.py")
    print(result)

    print(get_files_info(".","."))

if __name__ == "__main__":
    test()
