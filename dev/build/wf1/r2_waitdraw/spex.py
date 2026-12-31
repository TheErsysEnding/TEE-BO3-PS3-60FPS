"""SPE programs out of the original and out of our build (32 bit SPE ELF files)"""
import struct, os
E = open('@BO3@/input/EBOOT.elf', 'rb').read(); N = open('@BO3@/build/patch/zm_t35s.elf', 'rb').read()
P = {'dobj_skin': (0xcb6500, 65664), 'dobj_skel': (0xcc6580, 55552), 'model_skel': (0xcd3e80, 55936), 'r_model_skin': (0xbde180, 12608), 'fx_update': (0xd2f780, 92880), 'fx_update_portalled': (0xd46280, 101376), 'fx_update_remaining': (0xd5ee80, 99456), 'fx_draw': (0xce1900, 66496), 'fx_draw_sprite_geo': (0xcf1d00, 35604), 'fx_draw_trail_geo': (0xcfa880, 35988), 'fx_elemsetup': (0xd03580, 38040), 'fx_spawn': (0xd77300, 81104), 'r_dpvs_static': (0xbe1300, 17456), 'r_dpvs_dynmodel': (0xbe5780, 11924), 'r_sceneents_model': (0xc24100, 37072), 'r_add_bsp': (0xb63080, 19888), 'r_add_bsp_sun': (0xb67e80, 16276), 'r_add_staticmodel': (0xb6be80, 25876), 'r_add_staticmodel_sun': (0xb72400, 21652)}
os.makedirs('spe', exist_ok=True)
for n, (a, z) in P.items():
    o = a - 0x10000; b = E[o:o + z]; open('spe/%s.bin' % n, 'wb').write(b)
    print(n, 'same place in our build' if N[o:o + z] == b else 'moved')
N2 = {'entity_offload_spu': (0x2d35280, 0x1e380)}
for n, (a, z) in N2.items(): open('spe/%s.bin' % n, 'wb').write(N[a - 0x2ca0000 + 0xe40000:][:z])
