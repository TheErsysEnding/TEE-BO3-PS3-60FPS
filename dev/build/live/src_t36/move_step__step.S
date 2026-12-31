# step.S: the second slide of the step move (6bc998) is left out when it would only repeat the first one
#
# 6bc998(ap, ...) moves a walking zombie: slide (6bc238); blocked -> trace up by the step height (73ecc4), keep a copy of the
# state, slide again from the raised place with the old velocity, trace down, take the better result.
# In a crowd the trace up starts inside another zombie: its fraction is 0, the raised place is the old place, and the second
# slide gets exactly the input of the first one: same place, same velocity, same time, same bodies.
# Then the state after the second slide is the state after the first one, which is still there: no copy (2804 + 116 bytes),
# no second slide, no copy back. Only the trace down is still done, it decides about the velocity.
#
# registers of 6bc998 used here: r29 = ap, r23/r30 = &ap->pos.y/z, r28 = work record 28b1000, r26/r27 = mins/maxs,
# f31 = 0.0; frame: 112 trace result, 312 height of the copy, 3128 height at the start, 3156 end of the trace,
# 3300 = free word of the frame (between the last accessor at 3264..3299 and the saved r17 at 3304)
        .text
        .globl _start
_start:
# 6bcb10: bl 6bc238 (first slide): notes the entity that was already hit (by the ground trace) before the slide
        .globl st_first
st_first:
        lhz     0,28(3)
        stw     0,3300(1)
        b       a6bc238

# 6bcd78: ori r4,r29,0 : behind the trace up
        .globl st_up
st_up:
        lwz     0,128(1)                # how far up: bits of the fraction
        lwz     5,3300(1)
        cmpwi   0,0
        cmpwi   cr1,5,1023
        bne-    st_old
        bne-    cr1,st_old              # something was hit before the slide: the second slide would note another one
        lfs     1,0(30)                 # state after the first slide = state after the second one
        lfs     3,0(29)
        lfs     2,0(23)
        lwz     3,248(29)
        lhz     9,26(29)
        lwz     10,108(28)
        stfs    1,312(1)                # height of the copy, 6bd050 reads it
        fadds   1,1,31                  # down again by the way up = 0
        stfs    3,3156(1)
        stfs    2,3160(1)
        extsh   9,9
        addi    4,1,112
        stfs    1,3164(1)
        ori     5,29,0
        ori     6,26,0
        ori     7,27,0
        addi    8,1,3156
        bl      a73ecc4
        lis     3,0x6bc978@ha
        lfs     1,128(1)
        addi    3,3,0x6bc978@l
        lfd     2,8(3)                  # 1.0
        li      24,0
        fcmpu   cr0,1,2
        cror    6,1,2                   # way free (or no number in it, like the old code)
        beq     cr1,st_free
        lfs     1,120(1)
        lfs     2,16(3)                 # 0.3
        fcmpu   cr0,1,2
        cror    6,1,2
        bne+    cr1,st_done             # too steep: the old code copies the state after the first slide back, it is still there
        stw     24,8(28)
        bl      st_lerp
        b       a6bd02c                 # clip the velocity on the ground, as before
st_free:
        stw     24,8(28)
        bl      st_lerp
st_done:
        b       a6bd07c                 # li r3,1, end
st_old:
        ori     4,29,0
        b       a6bcd7c

# place = place + (end - place) * fraction, not when the trace started inside something
st_lerp:
        lbz     3,165(1)
        cmpwi   3,0
        bnelr
        addi    4,1,3156
        lfs     1,128(1)
        ori     3,29,0
        ori     6,29,0
        b       a971670
