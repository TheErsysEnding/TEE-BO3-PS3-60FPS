"""look.py: stops the original job at the draw of the n-th cloud (17f0c) and shows the state in the local store"""
from jr import *
def stop(at, n=0, kind=19, fd=None, keys=None, put=()):
    """runs the job until the instruction at 'at' is reached the first time (a branch to the end is written there)"""
    d = bytearray(open(IMG, 'rb').read()); d[at:at + 4] = P32(0x307fff80); m = Mem(); s = msim.Script(); return m, bytes(d)
if __name__ == '__main__':
    import mkjob
    d = bytearray(open(IMG, 'rb').read()); d[0x17f0c:0x17f10] = P32(0x307fff80); print(build('js', bytes(d)))
    m = Mem(); fd = 0x1997400
    x = run(m, 'js', bytes(d), 19, fd); print('stopped', x.info); np.save(H + 'ls_cloud.npy', np.frombuffer(x.ls, np.uint8))
