"""cmd.py seconds "command; command ...": sends commands to the plugin and prints the answer (one connection)"""
import sys; sys.path.insert(0, '@BO3@/src'); A = sys.argv[1:]; sys.argv = ['x']; sys.stdout.reconfigure(encoding='utf8', errors='replace')
from remote import send; from ps3 import *
f = ftp(); a = send(f, A[1], float(A[0]) + 20, 1.5, float(A[0])); print(a.strip()); f.quit(); sys.exit('KEINE ANTWORT' in a)
