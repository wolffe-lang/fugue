"""Show census output as it arrives and retain it for the caller."""
import subprocess
import sys
import threading


def stream(argv, timeout, cwd=None):
    child = subprocess.Popen(argv, cwd=cwd, text=True, stdout=subprocess.PIPE,
                             stderr=subprocess.PIPE, bufsize=1)
    output, errors = [], []

    def copy(source, destination, saved):
        for line in source:
            saved.append(line)
            print(line, end='', file=destination, flush=True)
        source.close()

    readers = [threading.Thread(target=copy, args=(child.stdout, sys.stdout, output)),
               threading.Thread(target=copy, args=(child.stderr, sys.stderr, errors))]
    for reader in readers:
        reader.start()
    try:
        child.wait(timeout=timeout)
    except subprocess.TimeoutExpired:
        child.kill()
        child.wait()
        for reader in readers:
            reader.join()
        raise subprocess.TimeoutExpired(argv, timeout, ''.join(output), ''.join(errors))
    for reader in readers:
        reader.join()
    return subprocess.CompletedProcess(argv, child.returncode, ''.join(output), ''.join(errors))
