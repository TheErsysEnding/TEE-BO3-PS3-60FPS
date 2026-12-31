"""Memory slots of the game's settings (hashed names): dvarslots.py name ...   prints slot address, register function and the default arguments
   as a module: slots() -> {name: (slot, register function)} for all names in NAMES"""
import sys; sys.path.insert(0, '@BO3@/src')
_a = sys.argv; sys.argv = ['x']; from dvarref import C, h, e, own; sys.argv = _a
NAMES = '''r_lodBiasRigid r_lodBiasSkinned r_lodScaleRigid r_lodScaleSkinned r_forceLod sm_sunEnable sm_spotEnable sm_maxLights sm_strictCull sm_sunSampleSizeNear sm_sunShadowScale sm_sunAlwaysCastsShadow
 sm_sunQuality sm_spotQuality sm_fastSunShadow r_dof_enable r_dof_tweak r_bloomTweaks r_bloomHiQuality r_blur r_fog r_fog_disable r_enableOccluders r_enableFlashlight r_drawWater r_exposureTweak r_dlightLimit
 r_skipPvs r_singleCell r_lockPvs r_portalWalkLimit r_portalMinRecurseDepth r_fullbright r_vsync r_enablePlayerShadow r_heroLighting r_grassEnable r_stream r_streamLowDetail r_streamFreezeState r_debugShader r_spotLightShadows
 r_spotLightEntityShadows r_spotLightSModelShadows r_zfar r_filmTweakEnable r_filmUseTweaks r_materialXYZ r_colorMap r_sun_from_dvars fx_drawClouds cg_drawGun cg_draw2D cg_fov com_maxfps com_smoothframes sv_network_fps ai_corpseCount ai_disableSpawn'''.split()
def slot(name):
    """first store of r3 behind the register call that follows the load of the hash"""
    for a in C.get(h(name), []):
        R = {}; call = None; x = a
        for x in range(a - 80, a + 160, 4):
            w = e.u(x); op = w >> 26; d = w >> 21 & 31; r = w >> 16 & 31; i = w & 0xffff; i -= 0x10000 if i & 0x8000 else 0
            if op == 15 and r == 0: R[d] = (i << 16) & 0xffffffff
            elif op == 36 and call and d == 3 and r in R: return (R[r] + i) & 0xffffffff, call
            elif op in (12, 13, 14) and r in R and d != r: R[d] = (R[r] + i) & 0xffffffff
            elif op == 18 and w & 1:
                if x > a and call: break
                if x > a: call = e.target(x)
    return None
def slots(): return {n: s for n in NAMES for s in [slot(n)] if s}
if __name__ == '__main__':
    F = {}
    for n in sys.argv[1:] or NAMES:
        s = slot(n)
        if s: print('%-28s slot %08x  register %x' % (n, s[0], s[1])); F.setdefault(s[1], []).append(n)
        else: print('%-28s -' % n)
    print({hex(k): len(v) for k, v in F.items()})
