"""gcmimp.py: all functions the game imports from cellGcmSys (name, import stub, callers), names found by calculating the numbers of the known function names"""
import sys, struct, hashlib; sys.path.insert(0, '@BO3@/src'); sys.argv = sys.argv[:1] + sys.argv[1:]
SFX = bytes.fromhex('6759659904250490566427499489741A')
N = '''cellGcmAddressToOffset cellGcmBindTile cellGcmBindZcull cellGcmDumpGraphicsError cellGcmGetConfiguration cellGcmGetCurrentBuffer cellGcmGetCurrentDisplayBufferId cellGcmGetCurrentField
cellGcmGetDebugOutputLevel cellGcmGetDefaultCommandWordSize cellGcmGetDefaultFifoSize cellGcmGetDefaultSegmentWordSize cellGcmGetDisplayBufferByFlipIndex cellGcmGetDisplayInfo cellGcmGetDrivingFrequency
cellGcmGetFlipStatus cellGcmGetLabelAddress cellGcmGetLastFlipTime cellGcmGetLastSecondVTime cellGcmGetMaxIoMapSize cellGcmGetNotifyDataAddress cellGcmGetOffsetTable cellGcmGetReport cellGcmGetReportDataAddress
cellGcmGetReportDataAddressLocation cellGcmGetReportDataLocation cellGcmGetTiledPitchSize cellGcmGetTileInfo cellGcmGetTimeStamp cellGcmGetTimeStampLocation cellGcmGetVBlankCount cellGcmGetVideoTime cellGcmGetZcullInfo
cellGcmInitCursor cellGcmInitDefaultFifoMode cellGcmInitSystemMode cellGcmIoOffsetToAddress cellGcmMapEaIoAddress cellGcmMapEaIoAddressWithFlags cellGcmMapLocalMemory cellGcmMapMainMemory cellGcmReserveIoMapSize
cellGcmResetFlipStatus cellGcmSetCursorDisable cellGcmSetCursorEnable cellGcmSetCursorImageOffset cellGcmSetCursorPosition cellGcmSetDebugOutputLevel cellGcmSetDefaultCommandBuffer cellGcmSetDefaultCommandBufferAndSegmentWordSize
cellGcmSetDefaultFifoSize cellGcmSetDisplayBuffer cellGcmSetFlip cellGcmSetFlipCommand cellGcmSetFlipCommandWithWaitLabel cellGcmSetFlipHandler cellGcmSetFlipImmediate cellGcmSetFlipMode cellGcmSetFlipStatus
cellGcmSetFlipStatus2 cellGcmSetGraphicsHandler cellGcmSetInvalidateTile cellGcmSetPrepareFlip cellGcmSetQueueHandler cellGcmSetSecondVFrequency cellGcmSetSecondVHandler cellGcmSetTile cellGcmSetTileInfo
cellGcmSetUserCommand cellGcmSetUserHandler cellGcmSetVBlankFrequency cellGcmSetVBlankHandler cellGcmSetWaitFlip cellGcmSetWaitFlipUnsafe cellGcmSetZcull cellGcmSortRemapEaIoAddress cellGcmTerm cellGcmUnbindTile
cellGcmUnbindZcull cellGcmUnmapEaIoAddress cellGcmUnmapIoAddress cellGcmUnreserveIoMapSize cellGcmCallback cellGcmDebugFinish _cellGcmInitBody _cellGcmSetFlipCommand _cellGcmSetFlipCommandWithWaitLabel _cellGcmSetFlipWithWaitLabel
cellGcmGpadGetStatus cellGcmGpadNotifyCaptureSurface cellGcmGpadCaptureSnapshot cellGcmSetFlipPrepareFlip cellGcmSetVBlankFrequency'''.split()
NID = {struct.unpack('<I', hashlib.sha1(n.encode() + SFX).digest()[:4])[0]: n for n in N}
if __name__ == '__main__':
    d = open('@BO3@/input/EBOOT.elf', 'rb').read(); u = lambda o: struct.unpack_from('>I', d, o)[0]
    ph = u(0x24); phoff = struct.unpack_from('>Q', d, 32)[0]; n = struct.unpack_from('>H', d, 56)[0]; S = [struct.unpack_from('>IIQQQQQQ', d, phoff + 56 * i) for i in range(n)]
    off = lambda a: next((s[2] + a - s[3] for s in S if s[0] == 1 and s[3] <= a < s[3] + s[5]), None)
    pp = next(s for s in S if s[0] == 0x60000002); o = pp[2]; lib = [u(o + 4 * i) for i in range(16)]; a0, a1 = lib[6], lib[7]; a = a0
    while a < a1:
        o = off(a); sz = d[o]; cnt = struct.unpack_from('>H', d, o + 6)[0]; nm = u(o + 16); nid = u(o + 20); st = u(o + 24); q = off(nm); name = d[q:d.index(b'\0', q)].decode()
        if name == 'cellGcmSys':
            for i in range(cnt):
                k = u(off(nid) + 4 * i); s = u(off(st) + 4 * i); print('%08x %-42s Stub %x, Zeiger %x' % (k, NID.get(k, '?'), s, st + 4 * i))
        a += sz
