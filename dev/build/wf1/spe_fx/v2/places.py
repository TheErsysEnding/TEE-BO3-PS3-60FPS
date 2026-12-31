"""places.py: what is changed in which effect program.  IMG: where the image is in bo3zmt35s, address of the program word in the record of the module"""
LINES = 0x3a180
NOP = 0x4020007f
IMG = {'fx_update_portalled': (0x2cd6280, 0x1cc598c), 'fx_update_remaining': (0x2ceee80, 0x1cc59b4), 'fx_update': (0x2cbf780, 0x1cc5964), 'fx_spawn': (0x2d07300, 0x1cc5b1c)}
# adr: heap, end of the heap, pointer to the system, portals: switch, number, list, planes of the camera, address of the planes
# memcpy: the old function (start, end), its room behind the first word is free for the loader of the build form
P = {'fx_update_portalled': dict(memcpy=(0x5110, 0x5270), adr=[0x389a0, 0x389b0, 0x389d0, 0x1cc00, 0x1cc10, 0x1cc20, 0x1cc30, 0x1cc40, 0x19840, 0x13fb8, 0, 0], lines=LINES, places=[
        (0x5110, 'br', 'ov_memcpy'), (0x6b90, 'br', 'ov_def'), (0x64bc, 'brsl', 'ov_portal', 0x13fb8), (0x10fbc, 'brsl', 'ov_rd', 0x194e8), (0xc424, 'brsl', 'ov_ag', 0x19348), (0xc4a8, 'brsl', 'ov_ag', 0x19348), (0xc4f4, 'brsl', 'ov_ag', 0x19348), (0xc51c, 'brsl', 'ov_ag', 0x19348),
        (0xf560, 'brsl', 'ov_rd', 0x19840), (0xf588, 'brsl', 'ov_rd', 0x19840), (0x6c4c, 'brsl', 'ov_rd', 0x19840), (0x1162c, 'brsl', 'ov_rd16', 0x19178), (0x11634, 'br', 0x11668), (0x1af14, 'brsl', 'ov_drop', 0x6690),
        (0xb84c, 'brsl', 'ov_axis', 0x19840), (0x10568, 'word', NOP, 0x18e80), (0x1059c, 'brsl', 'ov_getf', 0x194e8), (0xb150, 'brsl', 'ov_rd16', 0x19178)])}
