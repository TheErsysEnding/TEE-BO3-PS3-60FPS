"""simrun.py rec arg..: my copy of the simulator, run B gets the changed memory (MEMB)"""
import subprocess, sys
def run(rec, *a, b=True):
    c = 'cd @BO3_WSL@/build/wf2/mem/sim && ' + ('MEMB=1 ' if b else '') + './rsxsim ../../../../logs/snap/%s/frame.cmd ' % rec + ' '.join(a)
    return subprocess.run(['wsl', '-e', 'sh', '-c', c], stdin=subprocess.DEVNULL, capture_output=True, text=True, encoding='utf8', errors='replace').stdout
if __name__ == '__main__': print(run(sys.argv[1], *sys.argv[2:]))
