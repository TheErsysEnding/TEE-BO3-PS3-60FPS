#!/usr/bin/env python3
"""Build a PS3 GameData/Patch .pkg for BLES02166 (Update 1.07) that ONLY updates
PARAM.SFO (identical original 1.07 GD SFO) and USRDIR/EBOOT.BIN, without wiping
existing Update 1.07 files in /dev_hdd0/game/BLES02166/.

Run inside WSL where /usr/local/ps3dev/bin/{pkg.py,pkgcrypt,package_finalize} live:
  wsl -e python3 @BO3_WSL@/build/live/v24/make_pkg.py
"""
import hashlib
import os
import shutil
import subprocess
import sys

sys.path.insert(0, '/usr/local/ps3dev/bin')
import pkg as ps3pkg

CONTENT_ID = 'EP0002-BLES02166_00-BLACKOPS3TU50000'
STAGE = '@BO3_WSL@/build/live/v24/pkg_stage'
SFO_SRC = '@BO3_WSL@/input/PARAM.SFO'
EBOOT_SRC = '@BO3_WSL@/PS3/Zombies 24 Zum Spielen/EBOOT.BIN'
OUT_DIR = '@BO3_WSL@/PS3/Zombies 24 PKG'
OUT_PKG = os.path.join(OUT_DIR, 'TEE-BO3-PS3-60FPS-v24-BLES02166.pkg')
RAW_PKG = '@BO3_WSL@/build/live/v24/pkg_raw.pkg'
EXTRACT_DIR = '@BO3_WSL@/build/live/v24/pkg_verify'


def pack_gamedata_patch(folder, contentid, outname, eboot_type=ps3pkg.TYPE_NPDRMSELF):
    """Variant of ps3dev pkg.py pack() configured for ContentType=0x04 (GameData),
    PackageType=0x08 (GameData overwrite), preserving exact make_self_npdrm EBOOT.BIN bytes."""
    qadigest = hashlib.sha1()

    header = ps3pkg.Header()
    header.magic = 0x7F504B47
    header.type = 0x01  # Debug PKG before package_finalize -> pseudo-retail 0x80000001
    header.pkgInfoOff = 0xC0
    header.unk1 = 0x05
    header.headSize = 0x80
    header.itemCount = 0
    header.packageSize = 0
    header.dataOff = 0x140
    header.dataSize = 0
    for i in range(0x30):
        header.contentID[i] = 0
    for i in range(0x10):
        header.QADigest[i] = 0
        header.KLicensee[i] = 0

    metaBlock = ps3pkg.MetaHeader()
    metaBlock.unk1 = 1          # TLV 1: DRM Type
    metaBlock.unk2 = 4
    metaBlock.drmType = 3       # 3 = Free
    metaBlock.unk4 = 2          # TLV 2: Content Type
    metaBlock.unk21 = 4
    metaBlock.unk22 = 4         # 4 = GameData (NOT 5 = GameExec!)
    metaBlock.unk23 = 3         # TLV 3: Package Type / Flags
    metaBlock.unk24 = 4
    metaBlock.unk31 = 0x08      # 0x08 = GameData overwrite (preserves other files in BLES02166)
    metaBlock.unk32 = 4         # TLV 4: Package Size (8 bytes)
    metaBlock.unk33 = 8
    metaBlock.secondaryVersion = 0
    metaBlock.unk34 = 0
    metaBlock.dataSize = 0
    metaBlock.unk42 = 5         # TLV 5: make_package_npdrm revision & pkg version
    metaBlock.unk43 = 4
    metaBlock.packagedBy = 0x1061
    metaBlock.packageVersion = 0

    # Explicit ordered entries: PARAM.SFO, USRDIR, USRDIR/EBOOT.BIN
    entries = [
        ('PARAM.SFO', False, ps3pkg.TYPE_OVERWRITE_ALLOWED | ps3pkg.TYPE_RAW),
        ('USRDIR', True, ps3pkg.TYPE_OVERWRITE_ALLOWED | ps3pkg.TYPE_DIRECTORY),
        ('USRDIR/EBOOT.BIN', False, ps3pkg.TYPE_OVERWRITE_ALLOWED | eboot_type),
    ]
    files = []
    for rel, is_dir, flags in entries:
        fh = ps3pkg.FileHeader()
        fh.fileName = rel.encode('utf-8')
        fh.fileNameOff = 0
        fh.fileNameLength = len(fh.fileName)
        fh.fileOff = 0
        fh.fileSize = 0 if is_dir else os.path.getsize(os.path.join(folder, rel))
        fh.flags = flags
        fh.padding = 0
        files.append(fh)

    header.itemCount = len(files)
    dataToEncrypt = b''
    fileOff = 0x20 * len(files)
    for f in files:
        aligned = (f.fileNameLength + 0x0F) & ~0x0F
        f.fileNameOff = fileOff
        fileOff += aligned
    for f in files:
        f.fileOff = fileOff
        fileOff += (f.fileSize + 0x0F) & ~0x0F
        dataToEncrypt += f.pack()
    for f in files:
        aligned = (f.fileNameLength + 0x0F) & ~0x0F
        dataToEncrypt += f.fileName + b'\0' * (aligned - f.fileNameLength)

    fileDescLength = len(dataToEncrypt)
    for f in files:
        if (f.flags & 0xFF) != ps3pkg.TYPE_DIRECTORY:
            path = os.path.join(folder, f.fileNameStr())
            with open(path, 'rb') as fp:
                fileData = fp.read()
            qadigest.update(fileData)
            # Keep exact bytes of make_self_npdrm EBOOT.BIN untouched!
            dataToEncrypt += fileData
            pad = ((f.fileSize + 0x0F) & ~0x0F) - len(fileData)
            if pad > 0:
                dataToEncrypt += b'\0' * pad

    header.dataSize = len(dataToEncrypt)
    metaBlock.dataSize = header.dataSize
    header.packageSize = header.dataSize + 0x1A0

    head = header.pack()
    qadigest.update(head)
    qadigest.update(dataToEncrypt[:fileDescLength])
    qa = qadigest.digest()

    for i in range(0x10):
        header.QADigest[i] = qa[i]
    cid_b = contentid.encode('ascii')
    for i in range(min(len(cid_b), 0x30)):
        header.contentID[i] = cid_b[i]

    context = ps3pkg.keyToContext(header.QADigest)
    ps3pkg.setContextNum(context, 0xFFFFFFFFFFFFFFFF)
    licensee = ps3pkg.crypt(context, ps3pkg.listToString(header.KLicensee), 0x10)
    for i in range(min(len(cid_b), 0x10)):
        header.KLicensee[i] = licensee[i]

    with open(outname, 'wb') as outFile:
        packed_head = header.pack()
        outFile.write(packed_head)
        headerSHA = ps3pkg.SHA1(packed_head)[3:19]
        outFile.write(headerSHA)

        metaData = metaBlock.pack()
        metaBlockSHA = ps3pkg.SHA1(metaData)[3:19]
        metaBlockSHAPad = b'\0' * 0x30

        ctx1 = ps3pkg.keyToContext(list(metaBlockSHA))
        metaBlockSHAPadEnc = ps3pkg.crypt(ctx1, metaBlockSHAPad, 0x30)

        ctx2 = ps3pkg.keyToContext(list(headerSHA))
        metaBlockSHAPadEnc2 = ps3pkg.crypt(ctx2, metaBlockSHAPadEnc, 0x30)

        outFile.write(metaBlockSHAPadEnc2)
        outFile.write(metaData)
        outFile.write(metaBlockSHA)
        outFile.write(metaBlockSHAPadEnc)

        ctx3 = ps3pkg.keyToContext(header.QADigest)
        encData = ps3pkg.crypt(ctx3, dataToEncrypt, header.dataSize)
        outFile.write(encData)
        outFile.write(b'\0' * 0x60)

    print(header)


def main():
    assert os.path.isfile(SFO_SRC), f'Missing {SFO_SRC}'
    assert os.path.isfile(EBOOT_SRC), f'Missing {EBOOT_SRC}'
    if os.path.exists(STAGE):
        shutil.rmtree(STAGE)
    os.makedirs(os.path.join(STAGE, 'USRDIR'), exist_ok=True)
    os.makedirs(OUT_DIR, exist_ok=True)

    shutil.copy2(SFO_SRC, os.path.join(STAGE, 'PARAM.SFO'))
    shutil.copy2(EBOOT_SRC, os.path.join(STAGE, 'USRDIR', 'EBOOT.BIN'))

    # Step 1: pack debug GameData PKG
    pack_gamedata_patch(STAGE, CONTENT_ID, RAW_PKG, eboot_type=ps3pkg.TYPE_NPDRMSELF)

    # Step 2: verify debug PKG unpack matches byte-for-byte
    print('=== pkg.py -l (before finalize) ===')
    ps3pkg.listPkg(RAW_PKG)
    if os.path.exists(EXTRACT_DIR):
        shutil.rmtree(EXTRACT_DIR)
    os.makedirs(EXTRACT_DIR, exist_ok=True)
    old_cwd = os.getcwd()
    os.chdir(EXTRACT_DIR)
    ps3pkg.unpack(RAW_PKG)
    os.chdir(old_cwd)

    ext_root = os.path.join(EXTRACT_DIR, CONTENT_ID)
    for rel, orig in [('PARAM.SFO', SFO_SRC), ('USRDIR/EBOOT.BIN', EBOOT_SRC)]:
        a = open(orig, 'rb').read()
        b = open(os.path.join(ext_root, rel), 'rb').read()
        assert a == b, f'MISMATCH on {rel}: {len(a)} vs {len(b)}'
        print(f'VERIFY {rel}: BYTE-FOR-BYTE IDENTICAL ({len(a)} bytes, sha256={hashlib.sha256(a).hexdigest()[:16]}...)')

    # Step 3: finalize into pseudo-retail PKG (CFW installable)
    shutil.copy2(RAW_PKG, OUT_PKG)
    r = subprocess.run(['/usr/local/ps3dev/bin/package_finalize', OUT_PKG], capture_output=True, text=True)
    print('package_finalize rc:', r.returncode, r.stdout.strip(), r.stderr.strip())
    assert r.returncode == 0, 'package_finalize failed!'

    # Check finalized PKG header
    h = open(OUT_PKG, 'rb').read(0x40)
    pkg_type = int.from_bytes(h[4:8], 'big')
    print(f'FINAL PKG: {OUT_PKG}')
    print(f'  size={os.path.getsize(OUT_PKG)} bytes, header.type=0x{pkg_type:08x}, sha256={hashlib.sha256(open(OUT_PKG,"rb").read()).hexdigest()}')
    assert pkg_type == 0x80000001, f'Expected finalized retail header 0x80000001, got 0x{pkg_type:08x}'

    # Clean up temporary staging / verification files
    shutil.rmtree(STAGE, ignore_errors=True)
    shutil.rmtree(EXTRACT_DIR, ignore_errors=True)
    if os.path.exists(RAW_PKG):
        os.remove(RAW_PKG)


if __name__ == '__main__':
    main()
