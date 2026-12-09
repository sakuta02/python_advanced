import sys
from datetime import datetime
from functools import wraps


def run_with_timestamp(function, /, *args, **kwargs):
    stdout = sys.stdout
    original_write = stdout.write
    at_line_start = True

    def my_write(text):
        nonlocal at_line_start
        for line in text.splitlines(keepends=True):
            if at_line_start:
                time = datetime.now().strftime('%Y-%m-%d %H:%M:%S')
                line = f'[{time}]: {line}'
            original_write(line)
            at_line_start = line.endswith('\n')
        return len(text)

    stdout.write = my_write
    result = function(*args, **kwargs)
    stdout.write = original_write
    return result


def timed_output(function):
    @wraps(function)
    def wrapper(*args, **kwargs):
        return run_with_timestamp(function, *args, **kwargs)

    return wrapper


def redirect_output(filepath):
    def decorate(function):
        @wraps(function)
        def wrapper(*args, **kwargs):
            original_stdout = sys.stdout
            with open(filepath, 'w', encoding='utf-8') as output:
                sys.stdout = output
                result = function(*args, **kwargs)
                sys.stdout = original_stdout
            return result

        return wrapper

    return decorate


def main():
    original_write = sys.stdout.write
    run_with_timestamp(print, '1, 2, 3')
    assert sys.stdout.write == original_write

    @timed_output
    def print_greeting(name):
        print(f'Hello, {name}!')

    print_greeting('Nikita')

    filepath = 'function_output.txt'

    @redirect_output(filepath)
    def calculate():
        for power in range(1, 5):
            for num in range(1, 20):
                print(num ** power, end=' ')
            print()

    calculate()
    with open(filepath, encoding='utf-8') as output:
        print(output.read(), end='')


if __name__ == '__main__':
    main()
