#!/usr/bin/python3
"""Run one command in the test VM's serial root shell: vmsh.py SOCKET 'command' [seconds]."""

import re
import socket
import sys
import time

s = socket.socket(socket.AF_UNIX)
s.connect(sys.argv[1])
s.settimeout(1)
n = time.monotonic_ns()
mark = f"__END{n}__"
# Typed as __END""<n>__ so only the command's output, not an echoed command line, matches.
s.sendall(f'\necho __BEGIN""{n}__; {sys.argv[2]}; echo __END""{n}__\n'.encode())
out, end = b"", time.time() + float(sys.argv[3] if len(sys.argv) > 3 else 60)
while time.time() < end and mark.encode() not in out:
    try:
        out += s.recv(65536)
    except socket.timeout:
        pass
text = out.decode(errors="replace")
body = text.split(f"__BEGIN{n}__")[-1].split(mark)[0]
print(re.sub(r"\x1b\[[0-9;?]*[A-Za-z]", "", body))
