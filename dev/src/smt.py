"""Test: hardware thread priority. low(f) puts 'or 1,1,1' (low) into free slots (nop) of server functions, normal(f) takes it out"""
import sys, struct; sys.path.insert(0, '@BO3@/src')
from ab2 import *; import ldfile
S = {'zdenken': [0x6ae6e8,0x6ae71c,0x6ae730,0x6ae744,0x6ae770,0x6ae7ac,0x6ae7fc,0x6ae810,0x6ae860,0x6ae98c,0x6ae9b4,0x6ae9f8,0x6aeb9c,0x6aeba8],
     'zustand': [0x2927c0,0x2927d4,0x2927e0,0x292810,0x292850,0x29285c,0x292870], 'baum': [0x2ae5b0,0x2ae5c8,0x2ae5f4,0x2ae620,0x2ae62c,0x2ae678,0x2ae698,0x2ae6cc,0x2ae700,0x2ae734,0x2ae748,0x2ae758,0x2ae778,0x2ae78c],
     'gehen': [0x6ac254,0x6ac260,0x6ac2e0,0x6ac340,0x6ac494,0x6ac51c,0x6ac5d4,0x6bd2f8], 'senden': [0x5eda34,0x5eda5c,0x5eda6c,0x5edac0,0x5edac8,0x5edafc,0x5edbbc,0x5edc20,0x5edc48,0x5edc70,0x5edc9c]}
def put(f, names, w): o = ldfile.load(f, [ldfile.words(a, w) for n in names for a in S[n]]); assert '0 bad' in o, o
low = lambda *n: lambda f: put(f, n or S, 0x7c210b78); normal = lambda f: put(f, S, 0x60000000)
if __name__ == '__main__':
    f = ftp(); print(fps(f, 8)); ab(f, {'normal': normal, 'Server niedrig': low()}, 3, 7); normal(f); f.quit()
