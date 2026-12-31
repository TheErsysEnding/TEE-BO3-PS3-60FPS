"""ppcrun.py - runs functions of the game (or new ones) on the PC, on a copy of the game's memory.  English manual: README.md

as module:
    import sys; sys.path.insert(0, '@BO3@/src/ppc'); import ppcrun
    m = ppcrun.Machine('@BO3@/build/patch/zm_all10.elf')            # or Machine(elf, snap='folder with snap.json')
    m.map(0x40000000, 0x10000); m.write(0x40000000, b'...')
    r = m.call(0x985658, 0x40000000, 0x40000100, 4); print(r.r3, r.f1, r.n, m.changed()); m.reset()
    d = m.compare(0x985658, 0xdc7900, 0x40000000, 0x40000100, 4)             # old against new: d is empty when everything is equal
from the shell:
    ppcrun.py run  fn [r3=.. r4=.. f1=.. v2=hex] [elf=file] [snap=folder] [thread=main|server] [mem=addr:file] [map=addr:len] [hook=addr:value] [skipjobs] [quiet] [limit=n]
    ppcrun.py cmp  fnA fnB [the same] [ignore=from-to,..] [ret=r3,f1] [elf2=file for fnB]
    ppcrun.py cost fn [the same] [warm=1] [top=40] [by=fn|why|edge|addr|block] [model=game|alone]
    ppcrun.py mksnap folder addr=rawfile [addr=rawfile ..] [r3=..]           makes a snap.json out of raw memory dumps
"""
import sys, os, struct, subprocess, hashlib, json, time
H = os.path.dirname(os.path.abspath(__file__)).replace('\\', '/'); WIN = os.name == 'nt'; ROOT = '@BO3@/' if WIN else '@BO3_WSL@/'
OUT = ROOT + 'build/wf1/r2_waitscene/ppc/'; BASE = ROOT + 'build/patch/zm_all10.elf'; ORIG = ROOT + 'input/EBOOT.elf'
M64 = (1 << 64) - 1; M32 = 0xffffffff
CFLAGS = '-O2 -march=x86-64-v3 -ffp-contract=off -fno-strict-aliasing -fno-gcse -rdynamic -Wall -Wno-misleading-indentation -Wno-unused-variable'
STOP = ['ret', 'addr', 'hook', 'syscall', 'fault', 'illegal', 'trap', 'limit', 'jump', 'handler']           # why a run ended; 'ret' = the function returned
HK_STOP, HK_RET, HK_ASK, HK_C, HK_JUMP, HK_TRACE = 1, 2, 3, 4, 5, 6
THREADS = {'main': 0x10007060, 'server': 0x100e20f0}                                                       # r13 of the game's threads (the same in every start of the program so far)


def lin(p):
    """path as Linux sees it"""
    p = os.path.abspath(p).replace('\\', '/'); return '/mnt/' + p[0].lower() + p[2:] if WIN else p


def wsl(cmd):
    """runs one shell line under Linux -> text"""
    r = subprocess.run((['wsl', '-e'] if WIN else []) + ['sh', '-c', cmd], stdin=subprocess.DEVNULL, capture_output=True, text=True, encoding='utf8', errors='replace')
    if r.returncode: raise RuntimeError(cmd + '\n' + r.stdout[-3000:] + r.stderr[-3000:])
    return r.stdout + r.stderr


def binary():
    """compiles ppcrun.c when it changed; the name contains the checksum, so running copies are never replaced"""
    s = open(H + '/ppcrun.c', 'rb').read(); d = OUT + 'bin/'; n = d + 'ppcrun-' + hashlib.sha1(s + CFLAGS.encode()).hexdigest()[:10]
    if not os.path.exists(n):
        os.makedirs(d, exist_ok=True); t = n + '.%d' % os.getpid(); wsl('gcc %s -o %s %s -lm -ldl' % (CFLAGS, lin(t), lin(H + '/ppcrun.c')))
        try: os.replace(t, n)
        except OSError: pass                                                    # somebody else was faster
    return n


def plugin(src):
    """compiles own handlers in C (they include ppcrun.c with PLUGIN defined) -> path of the library"""
    s = open(src, 'rb').read() + open(H + '/ppcrun.c', 'rb').read(); n = OUT + 'bin/' + os.path.basename(src) + '-' + hashlib.sha1(s).hexdigest()[:10] + '.so'
    if not os.path.exists(n):
        os.makedirs(OUT + 'bin', exist_ok=True); t = n + '.%d' % os.getpid(); wsl('gcc %s -shared -fPIC -DPLUGIN -I%s -o %s %s' % (CFLAGS, lin(H), lin(t), lin(src)))
        try: os.replace(t, n)
        except OSError: pass
    return n


PPU = '/usr/local/ps3dev/ppu/bin/ppu-'; _nth = [0]
def ppc(files, at, defs=(), syms={}, flags='-O2 -mcpu=cell -maltivec -fno-builtin -fno-strict-aliasing -fno-jump-tables', out='own'):
    """compiles/assembles C and .S files for the PS3 with the program text at address at -> (bytes: text, constants, data; {symbol: address of the code}); 'TOC' = value for r2 that this code needs for its constants
    syms = addresses of functions of the game that the code calls"""
    d = OUT + 'own/'; os.makedirs(d, exist_ok=True); _nth[0] += 1; o = d + '%s.%d-%d' % (out, os.getpid(), _nth[0]); ob = []; c = []      # names of their own while it is made: several programs may compile at the same time
    for i, f in enumerate(files): b = lin(o + '.%d.o' % i); ob.append(b); c.append('%sgcc -c %s %s %s -o %s' % (PPU, '-x assembler-with-cpp' if f.endswith('.S') else flags, ' '.join('-D' + x for x in defs), lin(f), b))
    ld = o + '.ld'; open(ld, 'w', newline='\n').write('SECTIONS { . = %#x; .text : { *(.text .text.* .rodata .rodata.*) . = ALIGN(16); __opd = .; KEEP(*(.opd)) __opdend = .; } .data : { . = ALIGN(16); *(.data .data.* .sdata .bss .bss.* .sbss COMMON) . = ALIGN(16); BYTE(0) . = ALIGN(16); } .got : { *(.got .toc) } /DISCARD/ : { *(.comment .note* .eh_frame* .gnu*) } }\n' % at)
    c += ['%sld -m elf64ppc -nostdlib -e %#x -T %s %s -o %s %s' % (PPU, at, lin(ld), ' '.join('--defsym %s=%#x' % x for x in syms.items()), lin(o + '.elf'), ' '.join(ob)), '%sobjcopy -O binary %s %s' % (PPU, lin(o + '.elf'), lin(o + '.bin')), '%snm %s' % (PPU, lin(o + '.elf'))]
    try: t = wsl(' && '.join(c)); b = open(o + '.bin', 'rb').read()
    finally:
        for x in ['.%d.o' % i for i in range(len(files))] + ['.ld', '.elf', '.bin']:
            try: os.replace(o + x, d + out + x) if x in ('.elf', '.bin') else os.remove(o + x)             # own.elf, own.bin = what was made last (to look at)
            except OSError: pass
    sym = {q[2]: int(q[0], 16) for q in (l.split() for l in t.splitlines()) if len(q) == 3 and len(q[0]) == 16}; x, y = sym.pop('__opd'), sym.pop('__opdend')
    for k, v in list(sym.items()):
        if x <= v < y: sym[k], sym['TOC'] = struct.unpack_from('>QQ', b, v - at)               # function descriptor -> code
    return b + bytes(-len(b) % 4), sym


class Regs:
    """all registers.  r = 32 integers, f = 32 bit patterns (64 bit), v = 32 x 16 bytes; fl(i)/setfl(i, x) = floating point register as number"""
    __slots__ = ('r', 'f', 'v', 'lr', 'ctr', 'pc', 'cr', 'xer', 'fpscr', 'vrsave', 'vscr'); _S = struct.Struct('<32Q32Q512s3Q6I')
    def __init__(s): s.r = [0] * 32; s.f = [0] * 32; s.v = [bytes(16)] * 32; s.lr = s.ctr = s.pc = 0; s.cr = s.xer = s.fpscr = s.vrsave = 0; s.vscr = 0x10000
    def copy(s): t = Regs(); t.r = s.r[:]; t.f = s.f[:]; t.v = s.v[:]; [setattr(t, k, getattr(s, k)) for k in s.__slots__[3:]]; return t
    def pack(s): return s._S.pack(*[x & M64 for x in s.r], *s.f, b''.join(s.v), s.lr & M64, s.ctr & M64, s.pc & M64, s.cr, s.xer, s.fpscr, s.vrsave, s.vscr, 0)
    @classmethod
    def unpack(c, b): t = c(); x = c._S.unpack(b); t.r = list(x[:32]); t.f = list(x[32:64]); t.v = [x[64][i:i + 16] for i in range(0, 512, 16)]; t.lr, t.ctr, t.pc, t.cr, t.xer, t.fpscr, t.vrsave, t.vscr, _ = x[65:]; return t
    def fl(s, i): return struct.unpack('>d', struct.pack('>Q', s.f[i]))[0]
    def setfl(s, i, x): s.f[i] = struct.unpack('>Q', struct.pack('>d', x))[0]
    def vf(s, i): return struct.unpack('>4f', s.v[i])
    def vw(s, i): return struct.unpack('>4I', s.v[i])
    def show(s):
        o = []; [o.append(' '.join('r%-2d %016x' % (i, s.r[i]) for i in range(k, k + 4))) for k in range(0, 32, 4)]; o.append('lr %x ctr %x cr %08x xer %08x pc %x' % (s.lr, s.ctr, s.cr, s.xer, s.pc))
        o += [' '.join('f%-2d %-22.17g' % (i, s.fl(i)) for i in range(k, k + 4)) for k in range(0, 16, 4)]; o += [' '.join('v%-2d %s' % (i, s.v[i].hex()) for i in range(k, k + 2)) for k in range(0, 20, 2)]; return '\n'.join(o)


def vec(x):
    """16 bytes out of bytes, 4 floats, 4 integers or a hex text"""
    if isinstance(x, (bytes, bytearray)): b = bytes(x)
    elif isinstance(x, str): b = bytes.fromhex(x)
    elif isinstance(x, int): b = x.to_bytes(16, 'big')
    else: b = struct.pack('>4f', *x) if any(isinstance(y, float) for y in x) else struct.pack('>4I', *[y & M32 for y in x])
    assert len(b) == 16; return b


class RunError(Exception): pass


class Result:
    """end of a run: stop ('ret' = returned normally), msg, n = instructions, cyc = cycles of the model, regs, ext = calls that left the program [(address, args)], abi = registers that the function must keep but did not"""
    def __init__(s): s.stop = ''; s.msg = ''; s.n = 0; s.cyc = 0.0; s.regs = None; s.ext = []; s.abi = []; s.addr = 0; s.unal = 0
    ok = property(lambda s: s.stop == 'ret'); r3 = property(lambda s: s.regs.r[3]); f1 = property(lambda s: s.regs.fl(1)); r3s = property(lambda s: (s.regs.r[3] & M32 ^ 0x80000000) - 0x80000000)
    def __repr__(s): return '<%s r3=%x f1=%g n=%d%s%s>' % (s.stop, s.r3, s.f1, s.n, ' cycles=%.0f' % s.cyc if s.cyc else '', ' ' + s.msg if s.msg else '')


def elfsegs(path):
    f = open(path, 'rb').read(64); assert f[:4] == b'\x7fELF', path + ' is no ELF file'; o, = struct.unpack_from('>Q', f, 32); n, = struct.unpack_from('>H', f, 56); e, = struct.unpack_from('>Q', f, 24)
    with open(path, 'rb') as g: g.seek(o); t = g.read(56 * n)
    return e, [struct.unpack_from('>IIQQQQQQ', t, 56 * i) for i in range(n)]


def starts(path):
    """beginnings of all functions like prof.py uses them (elfppc.Elf), kept in a file because the search takes seconds"""
    import numpy as np
    k = hashlib.sha1(('%s %d %d' % (os.path.abspath(path), os.path.getsize(path), os.path.getmtime(path))).encode()).hexdigest()[:12]; c = OUT + 'bin/starts-' + k + '.npy'
    if not os.path.exists(c):
        sys.path.insert(0, ROOT + 'src'); from elfppc import Elf
        os.makedirs(OUT + 'bin', exist_ok=True); t = c + '.%d.npy' % os.getpid(); np.save(t, np.array(Elf(path).starts, np.uint32))
        try: os.replace(t, c)
        except OSError: pass
    return np.load(c)


SUFFIX = bytes.fromhex('6759659904250490566427499489741A')
def nid(name): return struct.unpack('<I', hashlib.sha1(name.encode() + SUFFIX).digest()[:4])[0]
def _paddata(m): m.write(m.regs.r[4] & M32, bytes(4)); return 0                      # cellPadGetData: length 0 = nothing new since the last question
def _padinfo(m): m.write(m.regs.r[3] & M32, struct.pack('>31I', 7, 1, 0, 1, *[0] * 13, 0x1f, *[0] * 13)); return 0     # cellPadGetInfo2: one standard controller on port 0
# system functions of the game with a ready answer: name -> (value for r3 or None, number of arguments that are compared) or name of a C handler
READY = {'cellPadGetData': _paddata, 'cellPadGetInfo2': _padinfo, 'sys_lwmutex_lock': (0, 1), 'sys_lwmutex_unlock': (0, 1), 'sys_lwmutex_trylock': (0, 1), 'sys_lwmutex_create': (0, 1), 'sys_lwmutex_destroy': (0, 1), 'sys_lwcond_signal': (0, 1), 'sys_lwcond_signal_all': (0, 1), 'sys_lwcond_wait': (0, 1),
         'sys_time_get_system_time': 'c_systime', 'sys_ppu_thread_get_id': 'thread_id', 'sys_spinlock_lock': (0, 1), 'sys_spinlock_unlock': (0, 1), 'cellSyncBarrierNotify': (0, 1), 'cellSyncMutexUnlock': (0, 1), 'cellSyncMutexTryLock': (0, 1), 'cellSyncMutexLock': (0, 1)}
OTHER = """sys_lwcond_create sys_lwcond_destroy sys_lwcond_signal_to sys_ppu_thread_create sys_ppu_thread_exit sys_ppu_thread_once sys_ppu_thread_register_atexit sys_ppu_thread_unregister_atexit sys_process_exit sys_process_at_Exitspawn sys_process_atexitspawn
sys_process_is_stack _sys_process_atexitspawn _sys_process_at_Exitspawn sys_game_process_exitspawn sys_game_process_exitspawn2 sys_initialize_tls sys_spu_image_import sys_spu_image_close sys_raw_spu_load sys_raw_spu_image_load sys_mmapper_allocate_memory sys_mmapper_map_memory
sys_mmapper_free_memory sys_mmapper_unmap_memory sys_mmapper_allocate_shared_memory sys_spinlock_initialize sys_spinlock_trylock console_getc console_putc console_write sys_prx_exitspawn_with_level sys_prx_get_module_id_by_name sys_prx_load_module sys_prx_start_module sys_prx_stop_module sys_prx_unload_module
_sys_printf _sys_snprintf _sys_sprintf _sys_vsnprintf _sys_vsprintf _sys_vprintf _sys_strlen _sys_strcmp _sys_strncmp _sys_strcpy _sys_strncpy _sys_strcat _sys_strncat _sys_strchr _sys_strrchr _sys_memset _sys_memcpy _sys_memmove _sys_memcmp _sys_malloc _sys_free _sys_heap_malloc _sys_heap_free _sys_heap_create_heap _sys_heap_delete_heap _sys_process_atexitspawn
cellSyncMutexInitialize cellSyncMutexLock cellSyncMutexTryLock cellSyncMutexUnlock cellSyncBarrierInitialize cellSyncBarrierNotify cellSyncBarrierWait cellSyncRwmInitialize cellSyncQueueInitialize cellSyncQueuePush cellSyncQueuePop cellSyncLFQueueInitialize
cellSpursInitialize cellSpursFinalize cellSpursAttachLv2EventQueue cellSpursDetachLv2EventQueue cellSpursSetMaxContention cellSpursSetPriorities cellSpursAddWorkload cellSpursShutdownWorkload cellSpursWaitForWorkloadShutdown cellSpursRemoveWorkload cellSpursReadyCountStore cellSpursReadyCountAdd cellSpursReadyCountSwap cellSpursReadyCountCompareAndSwap cellSpursWakeUp cellSpursGetInfo
cellSpursCreateTaskset cellSpursJoinTaskset cellSpursShutdownTaskset cellSpursCreateTask cellSpursSendSignal cellSpursEventFlagInitialize _cellSpursEventFlagInitialize cellSpursEventFlagAttachLv2EventQueue cellSpursEventFlagSet cellSpursEventFlagWait cellSpursEventFlagTryWait cellSpursEventFlagClear cellSpursEventFlagGetClearMode cellSpursSetExceptionEventHandler cellSpursInitializeWithAttribute cellSpursInitializeWithAttribute2 _cellSpursAttributeInitialize cellSpursAttributeSetNamePrefix cellSpursAttributeEnableSpuPrintfIfAvailable cellSpursAttributeSetSpuThreadGroupType
cellSpursAddUrgentCommand cellSpursRunJobChain cellSpursKickJobChain cellSpursCreateJobChain cellSpursCreateJobChainWithAttribute _cellSpursJobChainAttributeInitialize cellSpursShutdownJobChain cellSpursJoinJobChain cellSpursJobGuardInitialize cellSpursJobGuardNotify cellSpursJobGuardReset cellSpursJobChainAttributeSetName cellSpursJobChainAttributeSetHaltOnError cellSpursAddUrgentCall
cellFsOpen cellFsRead cellFsWrite cellFsClose cellFsLseek cellFsStat cellFsFstat cellFsOpendir cellFsReaddir cellFsClosedir cellFsMkdir cellFsUnlink cellFsRename cellFsRmdir cellFsFsync cellFsAioInit cellFsAioFinish cellFsAioRead cellFsAioWrite cellFsAioCancel cellFsGetFreeSize cellFsSdataOpen cellFsTruncate cellFsFtruncate cellFsChmod cellFsUtime cellFsGetDirectoryEntries cellFsStReadInit cellFsAllocateFileAreaWithoutZeroFill cellFsSetIoBufferFromDefaultContainer cellFsSetDefaultContainer
cellPadGetData cellPadGetInfo2 cellPadInit cellPadEnd cellPadSetPortSetting cellPadSetActDirect cellPadGetCapabilityInfo cellPadClearBuf cellPadPeriphGetInfo cellPadPeriphGetData cellKbInit cellKbRead cellKbSetCodeType cellKbSetReadMode cellKbGetInfo cellKbGetConfiguration cellKbCnvRawCode cellKbEnd cellMouseInit
cellAudioInit cellAudioQuit cellAudioPortOpen cellAudioPortClose cellAudioPortStart cellAudioPortStop cellAudioGetPortConfig cellAudioGetPortTimestamp cellAudioGetPortBlockTag cellAudioSetPortLevel cellAudioCreateNotifyEventQueue cellAudioSetNotifyEventQueue cellAudioRemoveNotifyEventQueue cellAudioAddData cellAudioAdd2chData cellAudioAdd6chData cellAudioMiscSetAccessoryVolume
_cellGcmInitBody cellGcmSetFlip cellGcmSetFlipMode cellGcmSetDisplayBuffer cellGcmSetFlipHandler cellGcmSetVBlankHandler cellGcmSetGraphicsHandler cellGcmSetUserHandler cellGcmGetConfiguration cellGcmGetControlRegister cellGcmGetLabelAddress cellGcmGetTiledPitchSize cellGcmBindTile cellGcmBindZcull cellGcmUnbindTile cellGcmUnbindZcull cellGcmSetTileInfo cellGcmSetTile cellGcmSetZcull cellGcmSetInvalidateTile
cellGcmMapMainMemory cellGcmMapEaIoAddress cellGcmMapEaIoAddressWithFlags cellGcmUnmapIoAddress cellGcmUnmapEaIoAddress cellGcmAddressToOffset cellGcmIoOffsetToAddress cellGcmReserveIoMapSize cellGcmGetFlipStatus cellGcmResetFlipStatus cellGcmGetVBlankCount cellGcmGetReport cellGcmGetReportDataAddress cellGcmGetReportDataAddressLocation cellGcmGetReportDataLocation cellGcmGetTimeStamp cellGcmGetTimeStampLocation cellGcmGetLastFlipTime cellGcmGetLastSecondVTime cellGcmGetCurrentField cellGcmGetMaxIoMapSize cellGcmSetPrepareFlip _cellGcmSetFlipCommand _cellGcmSetFlipWithWaitLabel cellGcmSetWaitFlip _cellGcmFunc15 cellGcmSetDefaultFifoSize cellGcmGetOffsetTable cellGcmSetDebugOutputLevel cellGcmSetSecondVHandler cellGcmSetSecondVFrequency cellGcmGetDisplayInfo cellGcmGetNotifyDataAddress cellGcmSetQueueHandler cellGcmInitDefaultFifoMode
cellSysutilRegisterCallback cellSysutilUnregisterCallback cellSysutilCheckCallback cellSysutilGetSystemParamInt cellSysutilGetSystemParamString cellMsgDialogOpen cellMsgDialogOpen2 cellMsgDialogClose cellMsgDialogAbort cellMsgDialogProgressBarInc cellMsgDialogProgressBarSetMsg cellSaveDataAutoLoad2 cellSaveDataAutoSave2 cellSaveDataListLoad2 cellSaveDataListSave2 cellVideoOutGetState cellVideoOutGetResolution cellVideoOutConfigure cellVideoOutGetConfiguration cellVideoOutGetDeviceInfo cellVideoOutGetNumberOfDevice cellVideoOutGetResolutionAvailability cellVideoOutGetDeviceInfo cellAudioOutGetSoundAvailability cellAudioOutGetSoundAvailability2 cellAudioOutConfigure cellAudioOutGetState cellAudioOutGetNumberOfDevice cellAudioOutGetDeviceInfo cellAudioOutGetConfiguration
cellSysmoduleLoadModule cellSysmoduleUnloadModule cellSysmoduleIsLoaded cellSysmoduleInitialize cellSysmoduleFinalize cellRtcGetCurrentTick cellRtcGetCurrentClockLocalTime cellNetCtlInit cellNetCtlTerm cellNetCtlGetState cellNetCtlGetInfo cellNetCtlNetStartDialogLoadAsync cellUserInfoGetStat sceNpManagerGetStatus sceNpBasicGetFriendListEntryCount sceNpManagerGetNpId""".split()
SYSCALLS = {43: ('sys_ppu_thread_yield', 0), 141: ('sys_timer_usleep', 0), 142: ('sys_timer_sleep', 0), 47: ('sys_ppu_thread_set_priority', 0), 48: ('sys_ppu_thread_get_priority', None), 85: ('sys_event_flag_wait', 0), 86: ('sys_event_flag_trywait', 0), 87: ('sys_event_flag_set', 0), 118: ('sys_event_flag_clear', 0),
            82: ('sys_event_flag_create', None), 90: ('sys_semaphore_create', None), 92: ('sys_semaphore_wait', 0), 93: ('sys_semaphore_trywait', 0), 94: ('sys_semaphore_post', 0), 102: ('sys_mutex_lock', 0), 103: ('sys_mutex_trylock', 0), 104: ('sys_mutex_unlock', 0), 107: ('sys_cond_wait', 0), 108: ('sys_cond_signal', 0), 109: ('sys_cond_signal_all', 0),
            130: ('sys_event_queue_receive', None), 131: ('sys_event_queue_tryreceive', None), 138: ('sys_event_port_send', 0), 145: ('sys_time_get_current_time', 'c_time'), 147: ('sys_time_get_timebase_frequency', 79800000), 97: ('_sys_lwmutex_lock', 0), 98: ('_sys_lwmutex_unlock', 0), 99: ('_sys_lwmutex_trylock', 0), 352: ('sys_memory_get_user_memory_size', None), 403: ('sys_tty_write', 0)}


def _tid(m):
    """sys_ppu_thread_get_id: every thread of the game has its id in front of its thread memory (r13 - 0x7030); the game compares it with a list to find out whether it is the main thread"""
    a = (m.regs.r[13] & M32) - 0x7030; i = struct.unpack('>Q', m.read(a, 8))[0] if a > 0 and m.mapped(a, 8) else 0; m.write(m.regs.r[3] & M32, struct.pack('>Q', i or 0x1000001)); return 0


class Machine:
    """one PPE with its own memory.  Every write of a run is remembered and can be taken back with reset()."""
    def __init__(s, elf=BASE, snap=None, stack=0x80000, imports=True, text=False):
        s.p = subprocess.Popen((['wsl', '-e'] if WIN else []) + [lin(binary())], stdin=subprocess.PIPE, stdout=subprocess.PIPE, bufsize=0)
        s._map = bytearray(1 << 20); s._q = []; s._nq = 0; s.regs = Regs(); s.hooks = {}; s.names = {}; s.toc = 0; s.tls = 0; s.elf = elf; s.segs = []; s.opd = (0, 0); s._st = None; s._sym = []; s.depth = 0; s._ncall = s._sysfn = None; s._sysfn = {}; s.ignore = []; s.mode = 0; s.snapregs = None; s._more = []; s._imp = {}; s.tocs = []; s.regions = []; s.seen = []; s.repaired = 0
        if elf: s.loadelf(elf, True)
        if snap: s.snapshot(snap, text)
        s.stack = None
        if s.snapregs and not s.snapregs.r[1]:                                          # memory without registers: thread() takes the state of a sleeping thread, otherwise own stack and the main thread's memory
            s.snapregs = None
            if any(a <= THREADS['main'] < b for a, b in s.regions): s.tls = THREADS['main']
        if stack and not s.snapregs:
            b = next(x for x in range(0xd0000000, 0x100000000, 0x1000000) if not any(a < x + stack and x < e for a, e in s.regions)); s.map(b, stack); s.write(b, b'\xfb' * stack); s.stack = (b, b + stack - 0x1000); s.write(s.stack[1], bytes(0x1000))
        for nr, (n, v) in SYSCALLS.items():
            if v is not None: s.syscall(nr, ret=v) if isinstance(v, int) else s.syscall(nr, c=v)
        if elf and imports and s.segs and s.segs[0][0] == 0x10000: s._imports()
        if os.path.exists(H + '/estimates.bin'): s.estimates(H + '/estimates.bin')
        s.flush()
    # ---- talking to the C part
    def post(s, c, d=b'', then=None):
        """queues a command; then(data) is called with the answer"""
        s._q.append(c.encode() + struct.pack('<I', len(d)) + d); s._more.append(then); s._nq += len(d)
    def _rd(s, n):
        b = bytearray()
        while len(b) < n:
            k = s.p.stdout.read(n - len(b))
            if not k: raise RunError('the C part ended (exit code %s)' % s.p.wait())
            b += k
        return bytes(b)
    def flush(s):
        """sends everything queued and returns the answers"""
        if not s._q: return []
        m = s._more; b = b''.join(s._q) + b'F'; s._q = []; s._more = []; s._nq = 0; v = memoryview(b)
        while v: v = v[s.p.stdin.write(v[:1 << 20]):]
        o = []; err = None
        for t in m:
            n, bad = struct.unpack('<IB', s._rd(5)); d = s._rd(n)
            if bad: err = err or RunError(d.decode('latin1'))
            elif t: d = t(d)
            o.append(d)
        if err: raise err
        return o
    def ask(s, c, d=b'', then=None): s.post(c, d, then); return s.flush()[-1]
    def close(s):
        try: s.p.stdin.close(); s.p.wait(5)
        except Exception: s.p.kill()
    def __enter__(s): return s
    def __exit__(s, *a): s.close()
    # ---- memory
    def map(s, a, n): s.post('m', struct.pack('<IQ', a, n)); s._map[a >> 12:(a + n + 4095) >> 12] = b'\1' * (((a + n + 4095) >> 12) - (a >> 12)) if n else b''
    def write(s, a, b):
        """writes into the start state; inside of a handler: like the program would (reset() takes it back)"""
        for i in range(0, len(b), 1 << 24): s.post('j' if s.depth else 'w', struct.pack('<I', a + i) + bytes(b[i:i + (1 << 24)]))
        if s._nq > 1 << 26: s.flush()
    def mapped(s, a, n=1): return all(s._map[p] for p in range(a >> 12, (a + n - 1 >> 12) + 1))                                              # is there memory?
    def poke(s, a, b): s.post('j', struct.pack('<I', a) + bytes(b))                  # counts as a change made by the run
    def read(s, a, n): return s.ask('r', struct.pack('<II', a, n))
    def w32(s, a, *x): s.write(a, struct.pack('>%dI' % len(x), *[y & M32 for y in x]))
    def wf(s, a, *x): s.write(a, struct.pack('>%df' % len(x), *x))
    def r32(s, a, n=None): x = struct.unpack('>%dI' % (n or 1), s.read(a, 4 * (n or 1))); return x if n else x[0]
    def rf(s, a, n=None): x = struct.unpack('>%df' % (n or 1), s.read(a, 4 * (n or 1))); return x if n else x[0]
    def loadfile(s, a, path, off=0, n=None): s.post('f', struct.pack('<IQQ', a, off, os.path.getsize(path) - off if n is None else n) + lin(path).encode() + b'\0')
    def loadelf(s, path, main=False):
        """all segments of an ELF file; main = the program itself (entry, TOC, thread memory)"""
        e, P = elfsegs(path); segs = [(p[3], p[3] + p[6]) for p in P if p[0] == 1 and p[6]]
        for t, fl, off, va, pa, fs, ms, al in P:
            if t == 1 and ms: s.map(va & ~0xffff, (va + ms + 0xffff & ~0xffff) - (va & ~0xffff)); fs and s.loadfile(va, path, off, fs)      # the PS3 gives whole pages of 64 KB
        s.segs += segs
        if main:
            s.flush(); x = s.r32(e, 2)
            if any(a <= x[0] < b for a, b in segs) and x[1]: s.toc = x[1]
            if s.toc and segs[0][0] == 0x10000 and os.path.getsize(path) > 14000000: s.opd = (0xdd40d0, 0xdd40d0 + 0x15d90)
            for t, fl, off, va, pa, fs, ms, al in P:
                if t == 7:                                                   # thread memory: 0x30 bytes in front, r13 = start + 0x7000
                    a = 0xcff00000; s.map(a, (ms + 0x30 + 0xffff) & ~0xffff); s.write(a + 0x30, s.read(va, fs)); s.tls = a + 0x30 + 0x7000
            j = path[:-4] + '.patch.json'
            if os.path.exists(j): J = json.load(open(j)); s.symbols({k: v for k, v in J['sym'].items() if J['cave'] <= v < J['cave'] + J['len'] and not k.startswith('.L') and '\x02' not in k and '\x01' not in k}, True)
    def snapshot(s, folder, text=False):
        """memory and registers of the running game: folder/snap.json.  A snapshot of the whole memory also holds the program that ran (a measuring build); program text and function descriptors nevertheless come from the program file, otherwise old and new file would run the same code.  text=True: from the snapshot"""
        J = json.load(open(os.path.join(folder, 'snap.json')))
        for a, n, f, o in J['regions']:
            a = int(a, 16) if isinstance(a, str) else a; e = a + n; whole = s.opd[0] and a <= 0x10000 and e > 0xde9e60 and not text
            for x, y in ((0xdd0000, s.opd[0]), (0xde9e60, e)) if whole else ((a, e),): s.map(x, y - x); s.loadfile(x, os.path.join(folder, f), o + x - a, y - x); s.regions.append((x, y))
        R = Regs(); q = {k: int(x, 16) if isinstance(x, str) else x for k, x in J.get('regs', {}).items()}
        for i in range(32): R.r[i] = q.get('r%d' % i, 0); R.f[i] = q.get('f%d' % i, 0); R.v[i] = q.get('v%d' % i, 0).to_bytes(16, 'big')
        for k in ('lr', 'ctr', 'pc', 'cr', 'xer', 'fpscr', 'vrsave'): setattr(R, k, q.get(k, 0))
        s.snapregs = R; s.flush()
        if R.r[2]: s.toc = R.r[2] & M32
        if R.r[13]: s.tls = R.r[13] & M32
        s.repaired = s._strings()
    def _strings(s):
        """A snapshot is not from one single moment: in all three so far a thread was still busy with the string table of the scripts while the memory was copied (free list in a circle, or free entries marked as used); the next new string would then hang at 1ad2ec.
        Table: 32768 entries (next, string or link back) at [e01e80], 2 bits of kind each at e01f00: 2 first of a ring, 1 inside a ring, 0 free; the free ones hang behind entry 0.  Puts free list and kinds in order again, only if they are wrong.  -> number of corrected entries"""
        import numpy as np
        n = 0x8000; inside = lambda a, k: any(x <= a and a + k <= y for x, y in s.regions)
        if not inside(0xe01e80, 0x2080): return 0
        T = s.r32(0xe01e80)
        if not inside(T, 4 * n): return 0
        t = np.frombuffer(s.read(T, 4 * n), '>u2').reshape(-1, 2).copy(); w = np.frombuffer(s.read(0xe01f00, n // 4), '>u4').astype(np.int64); i = np.arange(n); k0 = (w[i >> 4] >> (i * 2 & 30)) & 3; nx = t[:, 0].tolist(); k = k0.tolist(); isfree = bytearray(n + 0x8000); free = []; j = nx[0]
        while j and not isfree[j]:
            if j >= n: return 0                                  # not this table
            isfree[j] = 1; free.append(j); j = nx[j]
        if not j and not any(k[x] for x in free) and k.count(0) == len(free) + 1: return 0
        used = bytearray(n)
        for h in [x for x in range(1, n) if k[x] == 2 and not isfree[x]]:
            q = nx[h]
            while q != h and 0 < q < n and not isfree[q] and not used[q]: used[q] = k[q] = 1; q = nx[q]
            used[h] = 1
        if j: free += [x for x in range(1, n) if not used[x] and not isfree[x]]
        f = np.array([0] + free); u = t.copy(); u[f, 0] = np.append(f[1:], 0); u[f[1:], 1] = f[:-1]; k = np.array(k); k[f] = 0; bad = int(((u != t).any(1) | (k != k0)).sum()); v = np.zeros(n // 16, np.int64); np.bitwise_or.at(v, i >> 4, k << (i * 2 & 30)); s.write(T, u.tobytes()); s.write(0xe01f00, v.astype('>u4').tobytes()); s.keep(); return bad
    def loadcode(s, files, at, room=0, **k):
        """compiles own C or assembler files (see ppc()) and puts them to address at; room = bytes of memory behind it.  -> {name: address}; the functions can then be called by their name"""
        b, sym = ppc(files if isinstance(files, (list, tuple)) else [files], at, **k); s.map(at, len(b) + room); s.write(at, b); s.symbols({n: v for n, v in sym.items() if at <= v < at + len(b) and n != 'TOC'}, True)
        if 'TOC' in sym: s.tocs.append((at, at + len(b), sym['TOC']))
        return sym
    def overlay(s, path=BASE):
        """puts the new code of a patched program (its .patch.json tells where) next to the original one: old and new functions in one machine.  -> {name: address}"""
        J = json.load(open(path[:-4] + '.patch.json')); e, P = elfsegs(path); a, n = J['cave'], J['len']; t = [p for p in P if p[0] == 1 and p[3] <= a < p[3] + p[5]][0]; s.map(a, n); s.loadfile(a, path, a - t[3] + t[2], n)
        d = [p for p in P if p[0] == 1 and p[3] <= J['stat'] <= p[3] + p[6]][0]; s.map(J['stat'], d[3] + d[6] - J['stat']); q = {k: v for k, v in J['sym'].items() if a <= v < a + n and '\x02' not in k and '\x01' not in k}; s.symbols({k: v for k, v in q.items() if not k.startswith('.L')}, True); s.flush(); return q
    # ---- names
    def symbols(s, d, functions=False):
        """names for addresses {name: address}; functions = they are beginnings of functions"""
        for k, v in d.items(): s.names.setdefault(v, k)
        if functions: s._sym += list(d.values()); s._st = None
    def addr(s, x):
        """number, hex text or name -> address of the code (function descriptors are followed)"""
        if isinstance(x, str):
            q = [a for a, n in s.names.items() if n == x]
            x = q[0] if q else int(x, 16)
        return s.r32(x) if s.opd[0] <= x < s.opd[1] else x
    def fstarts(s):
        if s._st is None:
            import numpy as np
            L = [np.array(sorted(set(s._sym)), np.uint32)]
            if s.elf and s.toc and os.path.getsize(s.elf) > 14000000: L += [starts(ORIG), starts(s.elf)]
            s._st = np.unique(np.concatenate(L))
        return s._st
    def fn(s, a):
        """beginning of the function that contains a"""
        t = s.fstarts(); i = int(t.searchsorted(a, 'right')) - 1; return int(t[i]) if i >= 0 and a - int(t[i]) < 0x40000 else a
    def name(s, a, off=False): f = s.fn(a); n = s.names.get(a) or s.names.get(f); return ('%x' % f) + (' ' + n if n else '') + ('+%x' % (a - f) if off and a != f else '')
    def _imports(s):
        """the 306 imported system functions: known ones get a ready answer, the others stop the run with their name.  The hook sits behind the instruction that saves r2 for the caller."""
        import mmap as mm
        f = open(s.elf, 'rb'); d = mm.mmap(f.fileno(), 0, access=mm.ACCESS_READ); o = lambda a: a - 0x10000; u = lambda a: struct.unpack_from('>I', d, o(a))[0]; N = {nid(k): k for k in list(READY) + OTHER}
        _, P = elfsegs(s.elf); par = [p for p in P if p[0] == 0x60000002]
        if not par: return
        q = struct.unpack_from('>8I', d, par[0][2]); a, e = q[6], q[7]
        while a < e:
            n = struct.unpack_from('>H', d, o(a) + 6)[0]; lib = d[o(u(a + 16)):o(u(a + 16)) + 40].split(b'\0')[0].decode('latin1')
            for k in range(n):
                i = u(u(a + 20) + 4 * k); st = u(u(a + 24) + 4 * k) if not 0x10000 <= u(a + 24) < 0xdc0000 else u(u(a + 24) + 4 * k)
                nm = N.get(i, '%s_%08x' % (lib, i)); h = st + 16; s._imp[nm] = h; s.names[st] = s.names[h] = nm; r = READY.get(nm)
                if r is None: s.hook(h, stop=True, name=nm)
                elif r == 'thread_id': s.hook(h, py=_tid, args=0, name=nm)
                elif callable(r): s.hook(h, py=r, args=1, name=nm)
                elif isinstance(r, str): s.hook(h, c=r, args=0, name=nm)
                else: s.hook(h, ret=r[0], args=r[1], name=nm)
            a += d[o(a)]
        d.close(); f.close()
    # ---- replaced functions
    def hook(s, a, ret=None, py=None, c=None, to=None, trace=False, stop=False, args=None, log=True, name=None, void=False):
        """what happens when the run reaches address a (or the name of an imported function):
        ret=value: return value to the caller | void=True: return, r3 stays | py=function(m) -> r3 or None | c='name of a C handler' | to=address: run this other code | trace=True: only note it down | stop=True: stop
        args = number of argument registers that compare() compares (r3...), None = only the address"""
        if isinstance(a, str): a = s._imp.get(a) or s.addr(a)
        if to is not None: to = s.addr(to)
        k, v = (HK_ASK, 0) if py else (HK_C, 0) if c else (HK_JUMP, to) if to is not None else (HK_TRACE, 0) if trace else (HK_STOP, 0) if stop else (HK_RET, ret or 0)
        s.hooks[a] = (k, py, args, name or s.names.get(a) or '%x' % a)
        if name: s.names.setdefault(a, name)
        s.post('h', struct.pack('<I4BQ', a, k, args or 0, 1 if log and k not in (HK_STOP, HK_JUMP) else 0, 0 if void or ret is None and k == HK_RET else 1, v & M64) + (c or '').encode() + b'\0')
    def unhook(s, a=None):
        if a is None: s.hooks.clear(); s.post('H', struct.pack('<I', M32))
        else: a = s._imp.get(a) or s.addr(a) if isinstance(a, str) else a; s.hooks.pop(a, None); s.post('H', struct.pack('<I', a))
    def syscall(s, nr, ret=None, py=None, c=None, args=None, log=True):
        """answer for a system call, same meaning as in hook()"""
        s._sysfn[nr] = py; s.post('y', struct.pack('<I4BQ', nr, 0 if py or ret is None and not c else HK_C if c else HK_RET, args or 0, log, 1, (ret or 0) & M64) + (c or '').encode() + b'\0')
    def skipjobs(s):
        """waiting for SPE jobs is skipped (192ec wait for a counter, 61e640 wait for a list); what the SPEs would have calculated is missing then"""
        s.hook(0x192ec, ret=None, args=2, name='jobwait'); s.hook(0x61e640, ret=None, args=1, name='jobwait2')
    def thread(s, name='main'):
        """snapshot without registers, taken while the threads of the game slept: the next calls run on the stack and with the thread memory of this thread ('main', 'server' or a value of r13)"""
        t = THREADS.get(name, name); x = s.r32(s.r32(s.r32(t - 28556) + 4), 6)                # the jump buffer of the thread's main loop: r1, r2, r13 with 64 bits each
        if x[5] != t or not 0xd0000000 <= x[1] < 0xd1000000: raise RunError('no thread with r13 = %x and a jump buffer in this memory' % t)
        s.tls = t; s.snapregs = None; s.stack = (x[1] & ~0xffff, x[1]); return s
    def quiet(s, value=0):
        """imported functions and system calls without a ready answer return value instead of stopping the run; s.seen = [(name, r3..r8, called from)] tells which ones it were"""
        def f(n): return lambda m: (m.seen.append((n, [x & M32 for x in m.regs.r[3:9]], m.regs.lr & M32)), value)[1]
        for a, h in list(s.hooks.items()):
            if h[0] == HK_STOP and h[3] in s._imp: s.hook(a, py=f(h[3]), args=0, name=h[3])
        for n in range(1024):
            if n not in s._sysfn: s.syscall(n, py=f('system call %d' % n), args=0)
        return s
    def plugin(s, src): s.post('L', lin(plugin(src)).encode() + b'\0')
    def option(s, name, value=1):
        """mode (0 plain, 1 counters, 2 cost model), strict, tbmode, tb, tbstep, scfail, track, coldcache, costset (0 game, 1 alone), cost.<number of the model>: see README"""
        s.post('o', (struct.pack('<d', value) if name.startswith('cost.') else struct.pack('<Q', int(value))) + name.encode() + b'\0'); s.mode = value if name == 'mode' else s.mode
    def costs(s, preset=None, **k):
        """numbers of the cost model {name: cycles}; costs('game') = found with the recordings of the running game (start value), costs('alone') = documentation, nobody else on the processor; costs(l2=35, smt=1) changes some of them"""
        if preset: s.option('costset', ('game', 'alone').index(preset))
        for n, x in k.items(): s.option('cost.' + n, x)
        d = s.ask('M'); o = {}; i = 0
        while i < len(d): x, = struct.unpack_from('<d', d, i); j = d.index(b'\0', i + 8); o[d[i + 8:j].decode()] = x; i = j + 1
        return o
    def wasread(s):
        """with option track: the memory (pieces of 16 bytes) that the runs since option('track', 1) have read -> [(from, to)]; tells what a snapshot has to contain"""
        d = s.ask('T'); a = struct.unpack('<%dI' % (len(d) // 4), d); return [(a[i], a[i] + a[i + 1]) for i in range(0, len(a), 2)]
    def log(s):
        """own addition: with option track and log: numpy records (a = address/4, ph = phase + 1, mr/mw/rb = bytes read / written / read before written, pr/pw = first pc)"""
        import numpy as np; return np.frombuffer(s.ask('Y'), dtype=[('a', '<u4'), ('ph', 'u1'), ('mr', 'u1'), ('mw', 'u1'), ('rb', 'u1'), ('pr', '<u4'), ('pw', '<u4')])
    def estimates(s, path=None):
        """table file with the answers of the real processor for fres, frsqrte, vrefp, vrsqrtefp (made by build/wf1/replay/console/bench.py out of a dump of the console); None = without tables: correctly rounded values"""
        s.post('t', open(path, 'rb').read() if path else b'')
    # ---- running
    def start(s, fn, a=(), f=(), v=None, regs=None):
        """registers for a call: everything that is not given gets a pattern that stands out (and no memory exists at that address)"""
        R = Regs()
        if s.snapregs: R = s.snapregs.copy()
        else:
            for i in range(32): R.r[i] = 0xbad0bad000000000 | i << 8 | i; R.f[i] = 0x7ff4bad0bad00000 | i; R.v[i] = struct.pack('>4I', *[0x7fabad00 | i] * 4)
            R.r[1] = s.stack[1] if s.stack else 0; R.cr = 0x5a5a5a5a & 0xeeeeeeee
        R.r[2] = s.toc; R.r[13] = s.tls or R.r[13]
        for i, x in enumerate(a): R.r[3 + i] = int(x) & M64
        for i, x in enumerate(f): R.setfl(1 + i, x)
        for k, x in (v or {}).items(): R.v[k] = vec(x)
        for k, x in (regs or {}).items():
            if k[0] == 'r' and k[1:].isdigit(): R.r[int(k[1:])] = x & M64
            elif k[0] == 'f' and k[1:].isdigit(): R.setfl(int(k[1:]), x) if isinstance(x, float) else R.f.__setitem__(int(k[1:]), x)
            elif k[0] == 'v' and k[1:].isdigit(): R.v[int(k[1:])] = vec(x)
            else: setattr(R, k, x)
        if fn is not None:
            R.pc = s.addr(fn); R.lr = 0xfffffff0
            for x, y, t in s.tocs:
                if x <= R.pc < y and 'r2' not in (regs or {}): R.r[2] = t
        return R
    @staticmethod
    def _parse(d):
        t = Result(); st, hk, sy, fs, fea, n, un, cyc = struct.unpack_from('<4I3Qd', d); t.stop = STOP[st]; t.hooknr = hk; t.sysnr = sy; t.addr = fea; t.n = n; t.unal = un; t.cyc = cyc; t.regs = Regs.unpack(d[48:48 + 1072]); t.msg = d[48 + 1072:].decode('latin1'); return t
    def go(s, R=None, limit=2 * 10 ** 9, check=True, log=True, over=0):
        """runs from the registers R (default: m.regs, for example after a stop) until the function returns"""
        if R is not None: s.regs = R
        S0 = s.regs.copy(); n = 0; cyc = 0.0; un = 0
        while 1:
            s.post('S', s.regs.pack()); s.post('x', struct.pack('<IQ', over, max(0, limit - n))); t = s._parse(s.flush()[-1]); s.regs = t.regs; n += t.n; cyc += t.cyc; un += t.unal; over = 0
            if t.stop == 'hook':
                h = s.hooks[t.regs.pc]; s.depth += 1
                try: r = h[1](s)
                finally: s.depth -= 1
                if r == 'original': over = 1; continue
                if r is not None: s.regs.r[3] = int(r) & M64
                if s.regs.pc == t.regs.pc: s.regs.pc = s.regs.lr & ~3
                over = 2; continue
            if t.stop == 'syscall' and s._sysfn.get(t.sysnr):
                s.depth += 1
                try: r = s._sysfn[t.sysnr](s)
                finally: s.depth -= 1
                if r is not None: s.regs.r[3] = int(r) & M64
                continue
            break
        t.n = n; t.cyc = cyc; t.unal = un
        if log and not s.depth: t.ext = s.ext()
        if t.ok: q = t.regs; t.abi = ['r%d' % i for i in [1, 2, 13] + list(range(14, 32)) if q.r[i] != S0.r[i]] + ['f%d' % i for i in range(14, 32) if q.f[i] != S0.f[i]] + ['v%d' % i for i in range(20, 32) if q.v[i] != S0.v[i]] + ['cr%d' % i for i in (2, 3, 4) if (q.cr ^ S0.cr) >> (28 - 4 * i) & 15]
        elif check: raise RunError(s.where(t))
        return t
    def call(s, fn, *a, f=(), v=None, regs=None, limit=2 * 10 ** 9, check=True):
        """calls a function like the game does: a = r3, r4, ...; f = f1, f2, ...; v = {2: 16 bytes or 4 numbers}; regs = {'r14': .., 'cr': ..}"""
        if not s.depth: return s.go(s.start(fn, a, f, v, regs), limit, check)
        old = s.regs; R = old.copy(); R.r[3:11] = [int(x) & M64 for x in a] + R.r[3 + len(a):11]                    # out of a handler: a call inside of the call
        for i, x in enumerate(f): R.setfl(1 + i, x)
        R.r[1] -= 0x400; R.pc = s.addr(fn); R.lr = 0xfffffff0; t = s.go(R, limit, check, False); s.regs = old; return t
    def cycles(s, fn, *a, warm=1, **k):
        """one call in the cost model: caches emptied, warm calls first (the memory goes back to the start state after each), counters cleared, then the measured call -> Result (cyc = cycles, n = instructions); profile() shows where"""
        old = s.mode; s.option('mode', 2); s.option('coldcache')
        try:
            for i in range(warm): s.call(fn, *a, **k); s.reset()
            s.clearprofile(); return s.call(fn, *a, **k)
        finally: s.option('mode', old)
    def chain(s, R):
        """functions from the inside to the outside: program counter, link register, return addresses in the stack"""
        c = [R.pc & M32]; a = R.r[1] & M32; st = []
        for k in range(24):
            try: b = struct.unpack('>Q', s.read(a, 8))[0]; x = struct.unpack('>Q', s.read(b + 16, 8))[0] if 0 < b < 1 << 32 else 0
            except RunError: break
            if not x or x >> 32 or x & 3: break
            st.append(x); a = b
        if R.lr >> 32 == 0 and (not st or st[0] != R.lr): c.append(R.lr)
        return c + st
    def where(s, t):
        """text for a run that did not end normally"""
        R = t.regs; pc = R.pc - 4 if t.stop == 'syscall' else R.pc; w = ''
        if t.stop == 'addr' and R.pc in s.hooks: w = ' (%s)' % s.hooks[R.pc][3]
        if t.stop == 'syscall': w = ' (%s: no answer, see syscall())' % SYSCALLS.get(t.sysnr, ('unknown',))[0]
        try: c = ' < '.join(s.name(x, True) for x in s.chain(R) if x != 0xfffffff0)
        except Exception as e: c = '?'
        return '%s: %s%s | pc %x after %d instructions | %s | r3 %x r4 %x r5 %x r6 %x' % (t.stop, t.msg, w, pc, t.n, c, *R.r[3:7])
    def ext(s):
        """calls that left the program since the last question: [(address or -number of the system call, compared arguments)]"""
        def p(d):
            o = []
            for i in range(8, len(d), 76): i_, lr, na = struct.unpack_from('<3I', d, i); o.append((i_ if i_ < 1 << 31 else -(i_ & 0x7fffffff), struct.unpack_from('<%dQ' % na, d, i + 12)))
            return o
        return s.ask('e', then=p)
    def _ranges(s, d):
        n, by = struct.unpack_from('<IQ', d); o = []; i = 12
        while i < len(d): a, l = struct.unpack_from('<II', d, i); o.append((a, d[i + 8:i + 8 + l], d[i + 8 + l:i + 8 + 2 * l])); i += 8 + 2 * l
        s.nranges = n; s.nbytes = by; return o
    def _skip(s, R=None, more=()):
        """address ranges that do not count: the stack below the start value of r1 and the part of the caller's frame that the called function may use (up to r1+112)"""
        L = [tuple(x) for x in s.ignore] + [tuple(x) for x in more]
        if R is not None and R.r[1]: sp = R.r[1] & M32; L.append((max(0, sp - 0x100000), sp + 112))
        M = []
        for a, b in sorted(L):
            if M and a <= M[-1][1]: M[-1][1] = max(M[-1][1], b)
            else: M.append([a, b])
        s.post('i', b''.join(struct.pack('<II', a, b - a) for a, b in M))
    def changed(s, stack=False, ignore=(), limit=1 << 24):
        """[(address, old bytes, new bytes)] of everything the runs since the last reset()/keep() changed; without the stack of the last call"""
        s._skip(None if stack or not s.stack and not s.snapregs else (s.snapregs or s.start(None)), ignore); return s.ask('l', struct.pack('<Q', limit), s._ranges)
    def reset(s): s.post('u')                                                   # back to the start state
    def keep(s): s.post('c')                                                    # the present state becomes the start state
    # ---- two versions
    def compare(s, a, b, *args, f=(), v=None, regs=None, ignore=(), ret=('r3',), limit=2 * 10 ** 9, ext=True, abi=True):
        """same start, function a and function b: list of texts, empty = equal.  Compared: how it ended, all changed memory, the return registers ret, the calls that left the program, registers that must be kept.
        s.last = the two results; the memory is back in the start state afterwards"""
        R = s.start(a, args, f, v, regs); A = s.go(R.copy(), limit, False); s.post('s', struct.pack('<I', 0)); s.post('u')
        Q = R.copy(); Q.pc = s.addr(b); B = s.go(Q, limit, False); s._skip(R, ignore); D = s.ask('d', struct.pack('<IQ', 0, 1 << 20), s._ranges); s.post('u'); s.last = (A, B); return s._differ(A, B, D, ret, ext, abi)
    def _differ(s, A, B, D, ret, ext, abi):
        o = []
        if A.stop != B.stop or not A.ok: o.append('end: ' + ' | '.join(t.stop if t.ok else s.where(t) for t in (A, B)))
        for k in ret:
            i = int(k[1:]); x, y = [(t.regs.r if k[0] == 'r' else t.regs.f if k[0] == 'f' else t.regs.v)[i] for t in (A, B)]
            if x != y: o.append('%s: %s | %s' % (k, *[z.hex() if isinstance(z, bytes) else '%x' % z for z in (x, y)]))
        for a, x, y in D[:20]: o.append('memory %x: %s | %s' % (a, x[:32].hex(), y[:32].hex()))
        if D: o.append('memory: %d places, %d bytes different' % (s.nranges, s.nbytes))
        if ext and A.ext != B.ext:
            i = next((i for i, (x, y) in enumerate(zip(A.ext, B.ext)) if x != y), min(len(A.ext), len(B.ext))); w = lambda t: '%s%s' % (s.names.get(t.ext[i][0], '%x' % t.ext[i][0]), tuple('%x' % x for x in t.ext[i][1])) if i < len(t.ext) else 'none'
            o.append('outside call %d: %s | %s (%d and %d calls)' % (i, w(A), w(B), len(A.ext), len(B.ext)))
        if abi and set(B.abi) - set(A.abi): o.append('registers not restored by the second: ' + ' '.join(sorted(set(B.abi) - set(A.abi))))
        return o
    def check(s, a, b, cases, ret=('r3',), ignore=(), ext=True, abi=True, show=5, limit=10 ** 8, block=64):
        """many comparisons: cases = iterable of dicts {args, f, v, regs, mem: {address: bytes}} (mem is written into the start state and stays there for the next case)
        -> (number of cases, number of different ones); prints the first differences.  s.stat = instructions of a and b together"""
        ea, eb = s.addr(a), s.addr(b); n = bad = 0; s.stat = [0, 0]; Q = []; py = any(h[1] for h in s.hooks.values() if h[2] is not None and False)
        def job(c):
            R = s.start(ea, c.get('args', ()), c.get('f', ()), c.get('v'), c.get('regs')); R.pc = ea; [s.write(x, y) for x, y in (c.get('mem') or {}).items()]; o = []
            for k, e in enumerate((ea, eb)):
                R.pc = e; s.post('S', R.pack()); s.post('x', struct.pack('<IQ', 0, limit), lambda d: o.append(s._parse(d)))
                if k == 0: s.post('s', struct.pack('<I', 0))
                else: s._skip(R, ignore); s.post('d', struct.pack('<IQ', 0, 1 << 16), lambda d: o.append(s._ranges(d)))
                s.post('e', then=lambda d: o.append(d)); s.post('u')
            return R, c, o
        def done():
            nonlocal bad
            s.flush()
            for R, c, (A, xa, B, D, xb) in Q:
                s.stat[0] += A.n; s.stat[1] += B.n; same = A.stop == B.stop == 'ret' and not D and all((A.regs.r if k[0] == 'r' else A.regs.f if k[0] == 'f' else A.regs.v)[int(k[1:])] == (B.regs.r if k[0] == 'r' else B.regs.f if k[0] == 'f' else B.regs.v)[int(k[1:])] for k in ret)
                keepok = not abi or all(B.regs.r[i] == R.r[i] for i in [1, 2] + list(range(13, 32))) and B.regs.f[14:] == R.f[14:] and B.regs.v[20:] == R.v[20:] and not (B.regs.cr ^ R.cr) & 0x00fff000
                if same and keepok and (not ext or xa[8:] == xb[8:]): continue
                s.depth, k = 0, s.depth; [s.write(x, y) for x, y in (c.get('mem') or {}).items()]; d = s.compare(a, b, *c.get('args', ()), f=c.get('f', ()), v=c.get('v'), regs=c.get('regs'), ignore=ignore, ret=ret, ext=ext, abi=abi, limit=limit); s.depth = k       # once more the slow way, with handlers in Python and texts
                if d:
                    bad += 1
                    if bad <= show: print('case %d %s\n   ' % (n - len(Q) + [q[1] for q in Q].index(c), {k: x for k, x in c.items() if k != 'mem'}) + '\n   '.join(d))
            Q.clear()
        for c in cases:
            Q.append(job(c)); n += 1
            if len(Q) == block or s._nq > 1 << 25: done()
        done(); return n, bad
    # ---- counters
    def profile(s):
        """counters of the runs with option mode 1 or 2 since the last clearprofile()"""
        return Profile(s, s.ask('p'))
    def clearprofile(s): s.post('P')


def compare2(A, B, fa, fb=None, *args, f=(), v=None, regs=None, ignore=(), ret=('r3',), limit=2 * 10 ** 9, ext=True, text=False, differ=None):
    """like Machine.compare, but for two programs (old and new file) in two machines with the same start.  The program text (first segment) does not count unless text=True; ext compares the names of the calls; differ = {}: gets ['list'] = all different words [(address, a, b)]"""
    R = A.start(fa, args, f, v, regs); Q = B.start(fb if fb is not None else fa, args, f, v, regs); a = A.go(R, limit, False); b = B.go(Q, limit, False); ig = list(ignore) + ([] if text else [(0x10000, 0xdd0000)])
    da, db = [m.changed(ignore=ig) for m in (A, B)]; D = []
    for L, m, k in ((da, B, 0), (db, A, 1)):
        for x, old, new in L:
            y = m.read(x, len(new))
            if y != new and not (k and any(x == z[0] for z in D)): D.append((x, new, y) if not k else (x, y, new))
    if differ is not None: differ['list'] = sorted({(w, A.r32(w), B.r32(w)) for x, p, q in D for w in range(x & ~3, x + len(p), 4) if A.mapped(w, 4) and B.mapped(w, 4) and A.r32(w) != B.r32(w)})
    A.nranges = len(D); A.nbytes = sum(sum(p != q for p, q in zip(x, y)) for _, x, y in D); o = A._differ(a, b, sorted(D), ret, False, True); A.last = (a, b)
    if ext:
        x, y = [[(m.names.get(q[0], q[0]), q[1]) for q in t.ext] for m, t in ((A, a), (B, b))]
        if x != y: i = next((i for i, (p, q) in enumerate(zip(x, y)) if p != q), min(len(x), len(y))); o.append('outside call %d: %s | %s (%d and %d calls)' % (i, x[i:i + 1], y[i:i + 1], len(x), len(y)))
    A.reset(); B.reset(); return o


class Profile:
    """addr = {address: (count, taken, cycles, [L1I, L1D, L2, ERAT, branch misses, load-hit-stores])}, fns = {function: (calls, inclusive instructions, inclusive cycles)}, edges = {(call site, function): (calls, instructions, cycles)}
    A = the same as numpy records: a address, n count, t end of a straight run, c cycles, m events (EV), w what the cycles were spent with (WHY)"""
    EV = ('L1I', 'L1D', 'L2', 'ERAT', 'branch', 'LHS', 'TLB'); WHY = ('issue', 'latency', 'load', 'unit', 'jump', 'wrong', 'text', 'L2', 'memory', 'page', 'LHS', 'TLB', 'sync', 'agen', 'compare')
    def __init__(s, m, d):
        import numpy as np
        s.m = m; n, = struct.unpack_from('<I', d); t = np.dtype([('a', '<u4'), ('n', '<u4'), ('t', '<u4'), ('c', '<f4'), ('m', '<u4', len(s.EV)), ('w', '<f4', len(s.WHY))]); s.A = np.frombuffer(d, t, n, 4); o = 4 + n * t.itemsize
        k, = struct.unpack_from('<I', d, o); o += 4; s.fns = {}; s.edges = {}
        for i in range(k): f, c, l, y = struct.unpack_from('<IQQd', d, o + 28 * i); s.fns[f] = (c, l, y)
        o += 28 * k; k, = struct.unpack_from('<I', d, o); o += 4
        for i in range(k): q, f, c, l, y = struct.unpack_from('<IIQQd', d, o + 32 * i); s.edges[q, f] = (c, l, y)
    addr = property(lambda s: {int(x['a']): (int(x['n']), int(x['t']), float(x['c']), [int(y) for y in x['m']]) for x in s.A})
    def functions(s):
        """[(function, own instructions, own cycles, misses[6], calls, inclusive instructions, inclusive cycles)], most expensive first"""
        import numpy as np
        if not len(s.A): return []
        t = s.m.fstarts(); i = np.maximum(t.searchsorted(s.A['a'], 'right').astype(np.int64) - 1, 0); o = []
        for k in np.unique(i): q = s.A[i == k]; f = int(t[k]); x = s.fns.get(f, (0, 0, 0.0)); o.append((f, int(q['n'].sum(dtype=np.int64)), float(q['c'].sum(dtype=np.float64)), q['m'].sum(0, dtype=np.int64).tolist(), *x))
        return sorted(o, key=lambda x: (-x[2], -x[1]))
    def blocks(s):
        """straight pieces of code: [(from, to, times, instructions, cycles)]"""
        o = []; p = None
        for x in s.A:
            a, n, t, c = int(x['a']), int(x['n']), int(x['t']), float(x['c'])
            if p and a == p[1] and n == p[2] and not p[5]: p[1] = a + 4; p[3] += n; p[4] += c; p[5] = t
            else: p and o.append(tuple(p[:5])); p = [a, a + 4, n, n, c, t]
        if p: o.append(tuple(p[:5]))
        return o
    def causes(s, fn=None):
        """{cause: cycles} of the whole run or of one function: what the model says the time was spent with (names in WHY, explained in README)"""
        import numpy as np
        A = s.A
        if fn is not None: t = s.m.fstarts(); A = A[t[np.maximum(t.searchsorted(A['a'], 'right').astype(np.int64) - 1, 0)] == s.m.fn(s.m.addr(fn))]
        w = A['w'].sum(0, dtype=np.float64) if len(A) else np.zeros(len(s.WHY)); return {k: float(x) for k, x in sorted(zip(s.WHY, w), key=lambda x: -x[1]) if x}
    def show(s, top=40, by='fn'):
        """by = fn: functions | edge: calls | block: straight pieces | addr: instructions | why: functions with what their time was spent with"""
        F = s.functions(); N = sum(x[1] for x in F); C = sum(x[2] for x in F); nm = s.m.name; print('%d instructions%s in %d functions' % (N, ', %.0f cycles (%.2f per instruction)' % (C, C / max(1, N)) if C else '', len(F)))
        pc = lambda d, n=99: ' '.join('%s %.0f%%' % (k, 100 * x / sum(d.values())) for k, x in list(d.items())[:n] if x >= 0.005 * sum(d.values()))
        if C: print('time spent with: ' + pc(s.causes()))
        if by in ('fn', 'why'):
            print('%9s %5s %9s %9s %9s | %s | function   (own and incl in %s)' % ('own', '%', 'instr', 'incl', 'calls', ' '.join('%6s' % x for x in s.EV[:6]) if by == 'fn' else '%-66s' % 'time spent with', 'cycles' if C else 'instructions'))
            for f, n, c, m, k, i, y in F[:top]: print('%9.0f %5.1f %9d %9.0f %9d | %s | %s' % (c if C else n, 100 * (c / C if C else n / max(1, N)), n, y if C else i, k, ' '.join('%6d' % x for x in m[:6]) if by == 'fn' else '%-66s' % pc(s.causes(f), 6), nm(f)))
        elif by == 'edge':
            for (q, f), (k, i, y) in sorted(s.edges.items(), key=lambda x: (-x[1][2], -x[1][1]))[:top]: print('%9.0f %9d calls  %s -> %s' % (y if C else i, k, nm(q, True) if q else 'start', nm(f)))
        elif by == 'block':
            for a, b, t, n, c in sorted(s.blocks(), key=lambda x: (-x[4], -x[3]))[:top]: print('%9.0f %9d times %4d instr  %x..%x in %s' % (c if C else n, t, (b - a) // 4, a, b, nm(a)))
        else:
            for x in sorted(s.A, key=lambda x: (float(x['c']), int(x['n'])), reverse=True)[:top]: print('%9.0f %9d times  %x in %s  %s | %s' % (x['c'] if C else x['n'], x['n'], x['a'], nm(int(x['a'])), ' '.join('%s %d' % (a, b) for a, b in zip(s.EV, x['m']) if b), pc({k: float(w) for k, w in sorted(zip(s.WHY, x['w']), key=lambda q: -q[1]) if w}, 3) if C else ''))


def _num(x): return int(x, 0) if x[:2].lower() == '0x' or x.lstrip('-').isdigit() and len(x) != 8 else int(x, 16)      # 8 digits = an address
def main(A):
    c = A[0] if A else ''; P = [x for x in A[1:] if '=' not in x and x not in ('skipjobs', 'quiet')]; K = dict(x.split('=', 1) for x in A[1:] if '=' in x)
    if c == 'build': print(binary()); return 0
    if c == 'mksnap':
        d = P[0]; os.makedirs(d, exist_ok=True); J = {'regions': [], 'regs': {}}
        for k, x in K.items():
            if k[0] in 'rfv' and k[1:].isdigit() or k in ('pc', 'lr', 'ctr', 'cr', 'xer', 'msr', 'vrsave'): J['regs'][k] = '%x' % _num(x)
            else: J['regions'].append(['%x' % int(k, 16), os.path.getsize(x), os.path.relpath(x, d).replace('\\', '/'), 0])
        json.dump(J, open(d + '/snap.json', 'w', newline='\n'), indent=1); print(d + '/snap.json'); return 0
    if c not in ('run', 'cmp', 'cost') or not P: print(__doc__); return 2
    def make(elf):
        m = Machine(elf, K.get('snap'))
        for x in filter(None, K.get('map', '').split(',')): a, n = x.split(':'); m.map(int(a, 16), _num(n))
        for x in filter(None, K.get('mem', '').split(',')): a, n = x.split(':', 1); b = open(n, 'rb').read(); m.map(int(a, 16), len(b)); m.write(int(a, 16), b)
        for x in filter(None, K.get('hook', '').split(',')): a, n = x.split(':'); m.hook(a, ret=_num(n))
        if 'thread' in K: t = K['thread']; m.thread(t if t in THREADS else int(t, 16))
        if 'skipjobs' in A: m.skipjobs()
        if 'quiet' in A: m.quiet()
        return m
    regs = {}
    for k, x in K.items():
        if k[0] == 'r' and k[1:].isdigit() or k in ('lr', 'ctr', 'cr', 'xer'): regs[k] = _num(x)
        elif k[0] == 'f' and k[1:].isdigit(): regs[k] = float(x)
        elif k[0] == 'v' and k[1:].isdigit(): regs[k] = x
    lim = int(K.get('limit', 2 * 10 ** 9)); m = make(K.get('elf', BASE)); regs and print('with ' + ' '.join('%s=%s' % (k, '0x%x' % x if isinstance(x, int) else x) for k, x in regs.items()))
    if c == 'cmp':
        ig = [tuple(int(y, 16) for y in x.split('-')) for x in K.get('ignore', '').split(',') if x]; ret = [x for x in K.get('ret', 'r3').split(',') if x]
        if 'elf2' in K: B = make(K['elf2']); d = compare2(m, B, P[0], P[1] if len(P) > 1 else P[0], regs=regs, ignore=ig, ret=ret, limit=lim); B.close()
        else: d = m.compare(P[0], P[1], regs=regs, ignore=ig, ret=ret, limit=lim)
        a, b = m.last; print('\n'.join(d) if d else 'equal: %d and %d instructions, r3 %x, %d calls to the outside' % (a.n, b.n, a.r3, len(a.ext))); m.close(); return 1 if d else 0
    if c == 'cost': m.costs(K.get('model', 'game')); m.option('mode', int(K.get('mode', 2)))
    if 'warm' in K:
        for i in range(int(K['warm'])): m.call(P[0], regs=regs, limit=lim); m.reset()
        m.clearprofile()
    t = time.time(); r = m.go(m.start(P[0] if P[0] != 'snap' else None, regs=regs), lim, check=False); t = time.time() - t
    if c == 'cost': m.profile().show(int(K.get('top', 40)), K.get('by', 'fn'))
    print(r if r.ok else m.where(r)); print('%.3f s, %.0f million instructions per second' % (t, r.n / max(t, 1e-9) / 1e6))
    if c == 'run':
        q = m.changed(); print('%d places changed, %d bytes' % (m.nranges, m.nbytes))
        for a, x, y in q[:int(K.get('top', 40))]: print('  %x: %s -> %s' % (a, x[:32].hex(), y[:32].hex()))
        if r.abi: print('registers not restored: ' + ' '.join(r.abi))
    m.close(); return 0 if r.ok else 1


if __name__ == '__main__':
    sys.stdout.reconfigure(encoding='utf8', errors='replace'); sys.modules['ppcrun'] = sys.modules['__main__']; sys.exit(main(sys.argv[1:]))
