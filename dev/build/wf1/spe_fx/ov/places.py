"""places.py: what is changed in which effect program.  IMG: where the image is in bo3zmt35s, address of the program word in the record of the module"""
LINES = 0x3a180
NOP = 0x4020007f
IMG = {'fx_update_portalled': (0x2cd6280, 0x1cc598c), 'fx_update_remaining': (0x2ceee80, 0x1cc59b4), 'fx_update': (0x2cbf780, 0x1cc5964), 'fx_spawn': (0x2d07300, 0x1cc5b1c)}
# adr: heap, end of the heap, pointer to the system, portals: switch, number, list, planes of the camera, address of the planes
# memcpy: the old function (start, end), its room behind the first word is free for the loader of the build form
P = {'fx_update_portalled': dict(memcpy=(0x5110, 0x5270), adr=[0x389a0, 0x389b0, 0x389d0, 0x1cc00, 0x1cc10, 0x1cc20, 0x1cc30, 0x1cc40, 0x19840, 0x13fb8, 0, 0], lines=LINES, places=[
        (0x5110, 'br', 'ov_memcpy'), (0x6b90, 'br', 'ov_def'), (0x64bc, 'brsl', 'ov_portal', 0x13fb8), (0x10fbc, 'brsl', 'ov_rd', 0x194e8), (0xc424, 'brsl', 'ov_ag', 0x19348), (0xc4a8, 'brsl', 'ov_ag', 0x19348), (0xc4f4, 'brsl', 'ov_ag', 0x19348), (0xc51c, 'brsl', 'ov_ag', 0x19348),
        (0xf560, 'brsl', 'ov_rd', 0x19840), (0xf588, 'brsl', 'ov_rd', 0x19840), (0x6c4c, 'brsl', 'ov_rd', 0x19840), (0x1162c, 'brsl', 'ov_rd16', 0x19178), (0x11634, 'br', 0x11668), (0x1af14, 'brsl', 'ov_drop', 0x6690),
        (0xb84c, 'brsl', 'ov_axis', 0x19840), (0x10568, 'word', NOP, 0x18e80), (0x1059c, 'brsl', 'ov_getf', 0x194e8), (0xb150, 'brsl', 'ov_rd16', 0x19178)]),
     # no portals here; the filter (r93) is always 2 (11c88: il r7,2): effect + 180 and + 262 decide nothing (115e8 -> 1161c)
     'fx_update_remaining': dict(memcpy=(0x5110, 0x5270), adr=[0x37220, 0x37230, 0, 0, 0, 0, 0, 0, 0x19108, 0, 0, 0], lines=LINES, places=[
        (0x5110, 'br', 'ov_memcpy'), (0x6b40, 'br', 'ov_def'), (0x10f6c, 'brsl', 'ov_rd', 0x18db0), (0xc3d4, 'brsl', 'ov_ag', 0x18c10), (0xc458, 'brsl', 'ov_ag', 0x18c10), (0xc4a4, 'brsl', 'ov_ag', 0x18c10), (0xc4cc, 'brsl', 'ov_ag', 0x18c10),
        (0xf510, 'brsl', 'ov_rd', 0x19108), (0xf538, 'brsl', 'ov_rd', 0x19108), (0x6bfc, 'brsl', 'ov_rd', 0x19108), (0x115e0, 'brsl', 'ov_rd16', 0x18a40), (0x115e8, 'br', 0x1161c), (0x1a7dc, 'brsl', 'ov_drop', 0x6640),
        (0xb7fc, 'brsl', 'ov_axis', 0x19108), (0x10518, 'word', NOP, 0x18748), (0x1054c, 'brsl', 'ov_getf', 0x18db0), (0xb100, 'brsl', 'ov_rd16', 0x18a40)]),
     # filter 1: effect + 160, + 180, + 262 are read together; no modules, so the lines lie in the free room between the data and the block
     'fx_update': dict(memcpy=(0x5120, 0x5280), adr=[0x21a20, 0x21a30, 0, 0, 0, 0, 0, 0, 0x179c0, 0, 0, 0], lines=0x30000, places=[
        (0x5120, 'br', 'ov_memcpy'), (0x6448, 'br', 'ov_def'), (0xf7e4, 'brsl', 'ov_rd', 0x17668), (0xbbac, 'brsl', 'ov_ag', 0x174c8), (0xbc30, 'brsl', 'ov_ag', 0x174c8), (0xbc7c, 'brsl', 'ov_ag', 0x174c8), (0xbca4, 'brsl', 'ov_ag', 0x174c8),
        (0xdd60, 'brsl', 'ov_rd', 0x179c0), (0xdd88, 'brsl', 'ov_rd', 0x179c0), (0x6504, 'brsl', 'ov_rd', 0x179c0), (0xfe58, 'brsl', 'ov_rd16', 0x172f8), (0xfe4c, 'brsl', 'ov_e160', 0x17430), (0xfe64, 'brsl', 'ov_e180', 0x17430), (0xfe80, 'brsl', 'ov_e262', 0x172f8),
        (0xafd4, 'brsl', 'ov_axis', 0x179c0), (0xed90, 'word', NOP, 0x17000), (0xedc4, 'brsl', 'ov_getf', 0x17668), (0xa978, 'brsl', 'ov_rd16', 0x172f8)])}
