"""Slow read only memory reads through webMAN's web page. hpeek.py ip pid addr len [addr len ...]"""
import urllib.request, re, sys, time
def get(ip, pid, addr, n):
    out = b''
    while len(out) < n:
        k = min(256, n - len(out))
        h = urllib.request.urlopen('http://%s/getmem.ps3mapi?proc=0x%08x&addr=0x%08X&len=%d' % (ip, pid, addr + len(out), k), timeout=15).read().decode('latin1')
        m = max(re.findall(r'[0-9A-F]{16,}', h), key=len); b = bytes.fromhex(m[:len(m)//2*2])
        if len(b) < k: raise IOError('%d of %d' % (len(b), k))
        out += b[:k]; time.sleep(.7)
    return out
if __name__ == '__main__':
    a = sys.argv
    for i in range(3, len(a), 2):
        b = get(a[1], int(a[2], 16), int(a[i], 16), int(a[i+1], 16)); print(a[i]); [print('  ', b[j:j+32].hex(' ', 4)) for j in range(0, len(b), 32)]
