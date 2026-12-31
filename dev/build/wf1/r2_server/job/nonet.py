"""Imported first by all my tools: this task must never contact the console or any other machine. Every connection attempt stops the program."""
import socket, http.client, ftplib
def _stop(*a, **k): raise SystemExit('nonet.py: network access refused, a module of src that talks to the console was imported by mistake')
socket.socket.connect = _stop; socket.socket.connect_ex = _stop; socket.create_connection = _stop
http.client.HTTPConnection.connect = _stop; ftplib.FTP.connect = _stop
