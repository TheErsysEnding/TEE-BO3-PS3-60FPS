# Texts whose width is not a whole number.  The update function of a text element (7af160) measures the text and writes the right (or left) end of its rectangle.
# It compares the new value as a floating point number with the stored whole number: 212.27 is never equal to 212, so such a text never counted as settled. It was
# measured, arranged and (when visible) recorded again in EVERY picture (20 texts, 14 of them invisible).
# Here a text also counts as settled when the number that would be stored is the one that is already stored (the next picture would compute exactly the same again).
# Such a text gets a mark: the highest bit of its flags (+8), which no code of the game looks at.  Mark + flag "settled" (bit value 2) = the old game would not have the flag.
# Only when nothing can change the text without a notice (st_safe): no children, no clip shape, and no element above it has an update function of its own (such functions move,
# fade or line up elements in every picture; 7af800 tells the elements it moves, not all others were read).  Everything else that changes a text or an element above it clears the flag "settled",
# as for all other elements, or is done by a script: st_fetch takes mark and flag away before a script function works with the element.  So does st_entry before the old code runs.
# Names of keys ([{+...}]) and values of the game ($(...)) in a text can change by themselves: such a text does not settle here.
# So can colours of the teams and pictures by name (^8, ^9, ^B..^, ^H, ^I).
# The drawing of a visible text without a font chooses one, and the text is measured again with it: such a text does not settle here.
# A text that is measured in every picture is also recorded in every picture.  A drawing function put in later (setupDistanceIndicator: 7ae4e0 writes the distance to a point into
# the text) may count on that: only plain texts and pictures settle here (st_plain).
#
# A walk over the tree can miss elements: when a script called in the walk takes the element out of its list at which the walk stands (end of an animation: close()), the walk does not
# come to the brothers after it, but the elements above them are settled at the end of the walk all the same.  A change above such a text would never arrive (the old game measures and
# records the text in the next picture again).  So every walk has a number (in the last word of the top element of the tree, +284, which no code of the game uses), every marked text
# and every marked list keeps the number of the last walk that came to it, and it stays settled only when the walk before this one came to it as well.
#
# Texts in a horizontal list (7af800, the name of the weapon): the list moves and measures its elements again as long as one of them is not settled.  ls_entry lets the old code
# work and compares all bytes of the elements before and after it: when nothing has changed, the next picture would do the same again, and the texts get flag, mark and a second
# mark (the bit below: settled as an element of this list; a text with the first mark only has settled before the element above it was made a list).
# As soon as anything in the list, the list itself or the element above it is not settled, all marks in the list are taken away before the old code runs.
 .text
 .align 4
 .set MAX,3                      # elements in a list that is compared
 .set FR,176+288*MAX
 .globl st_right
st_right: fsel 1,4,1,3           # 7af280: f3 = new right end, f1 = 32767, f2 = -32767, f4 = f3 - f1, f5 = f2 - f3, r26 = 1 (0 = is being animated), r30 = Lua state, r31 = element
 fsel 1,5,2,1
 lha 6,40(31)
 fctiwz 1,1
 stfd 1,24(1)
 lha 3,30(1)
 sth 3,40(31)
 b 1f
 .globl st_left
st_left: fsel 1,4,1,3            # 7af32c: the same for the left end
 fsel 1,5,2,1
 lha 6,36(31)
 fctiwz 1,1
 stfd 1,24(1)
 lha 3,30(1)
 sth 3,36(31)
1: cmpw 3,6                      # another number than before: not settled, as before
 cmpwi 6,26,0
 li 26,0
 bne 9f
 beq 6,9f
 lwz 0,192(31)
 bl st_plain
 bne 9f
 mr 12,31
 bl st_safe
 bne 9f
 bl st_text
 li 26,0
 bne 9f
 mr 12,31
 bl st_safe                      # r12 = the top element
 lwz 4,284(12)
 ld 3,8(31)
 li 26,1                         # 7af368 sets the flag
 stw 4,284(31)
 rldimi 3,26,63,0
 std 3,8(31)
9: b a7af348

# 79621c (was bl 795c64): a new walk over the tree below the top element r4
 .globl st_walk
st_walk: cmpwi 4,0
 beq 1f
 lwz 9,284(4)
 addi 9,9,1
 stw 9,284(4)
1: b a795c64

# the start of 7af160: a settled text has nothing to do, but only as long as st_safe says so
 .globl st_entry
st_entry: lwz 0,12(4)
 lwz 10,204(4)
 andi. 0,0,2
 cmpwi 6,10,0
 beq 7f
 mr 12,4
 bne 6,7f                        # animated
 mflr 11
 bl st_safe
 mtlr 11
 bne 7f
 andi. 0,0,2
 lwz 9,8(4)
 beq 7f                          # an element above is not settled
 lwz 10,284(12)                  # number of this walk
 cmpwi 9,0
 lwz 9,284(4)                    # number of the last walk that came here
 bgelr                           # settled in the old game as well: nothing to do
 subf 9,9,10
 cmpwi 9,1
 bne 7f                          # the walk before this one did not come here
 stw 10,284(4)
 blr
7: mflr 11                       # the old way, with the flags the old game would have
 mr 12,4
 bl st_clear
 mtlr 11
 stdu 1,-176(1)
 b a7af164

# the end of 9c6bac: a script function has fetched the element r3
 .globl st_fetch
st_fetch: cmpwi 3,0
 beq 3f
 lwz 11,188(3)                   # update function
 lwz 10,168(3)                   # parent
 mr 12,3
 bl st_clear
 lis 8,0xde
 addi 8,8,0x47e8                 # descriptor of 7af800
 cmpw 11,8
 bne 1f
 lwz 12,180(3)                   # a list: all its elements
 bl st_all
1: cmpwi 10,0
 beq 3f
 lwz 11,188(10)
 cmpw 11,8
 bne 3f
 lwz 12,180(10)                  # an element of a list: all of them
 bl st_all
3: ld 0,144(1)
 b a9c6ce4

# r12 = first of some brothers: all of them get the flags of the old game back (changes only r0, r9, r12, cr0).  The old game measured such a text in every picture, and that
# makes its recorded quads out of date (53bf84): so a change that comes between arranging and drawing is drawn in the same picture as before.
st_all: cmpwi 12,0
 beqlr
1: ld 0,8(12)
 li 9,-3
 cmpdi 0,0
 bge 2f
 rldicl 0,0,0,2
 and 0,0,9
 lwz 9,212(12)                   # recorded quads
 std 0,8(12)
 li 0,1
 cmpwi 9,0
 beq 2f
 stb 0,22(9)                     # out of date, as always in the old game
2: lwz 12,176(12)
 cmpwi 12,0
 bne 1b
 blr
# the same for one element
st_clear: ld 0,8(12)
 li 9,-3
 cmpdi 0,0
 bgelr
 rldicl 0,0,0,2
 and 0,0,9
 lwz 9,212(12)
 std 0,8(12)
 li 0,1
 cmpwi 9,0
 beqlr
 stb 0,22(9)
 blr

# r0 = drawing function of an element: eq = a text, a picture or nothing (changes only r0, cr0)
st_plain: cmpwi 0,0
 beqlr
 xoris 0,0,0xde
 cmplwi 0,0x4778
 beqlr
 cmplwi 0,0x4758
 beqlr
 cmplwi 0,0x47d8                 # a text that is never recorded
 blr

# is there nothing that could change the text r12 without a notice?  -> eq = safe, r12 = the top element, r0 = flags of the text and of all elements above it, "and" (changes only r0, r9, r10, r12)
st_safe: lwz 0,12(12)
 lwz 9,180(12)                   # children
 rlwinm 10,0,0,29,29             # clip shape
 or. 9,9,10
 bnelr
st_above: lwz 10,168(12)         # and above the element r12?
 cmpwi 10,0
 beqlr
1: lwz 9,12(10)
 mr 12,10
 and 0,0,9
 lwz 9,188(10)                   # update function of an element above
 lwz 10,168(10)
 cmpwi 9,0
 bnelr
 cmpwi 10,0
 bne 1b
 blr

# can the text r31 change by itself?  -> eq = no.  r30 = Lua state; changes r26 and what every function may change
st_text: lwz 4,4(31)             # font
 lha 5,34(31)                    # opacity
 cmpwi 4,0
 bne 2f
 cmpwi 5,0
 bgt 9f                          # -> ne
2: lwz 5,220(31)                 # the text itself, the same way as 7956d8 gets it
 mflr 26
 cmpwi 5,-2
 beq 8f
 li 4,-10000
 mr 3,30
 extsw 5,5
 bl a9b47bc
 mr 3,30
 li 4,-1
 bl a975464
 lwz 4,36(30)
 mtlr 26
 addi 4,4,-8
 cmpwi 3,0
 stw 4,36(30)
 beq 8f
 lbz 4,0(3)
3: cmpwi 4,0
 cmpwi 1,4,0x5e                  # ^
 cmpwi 6,4,0x5b                  # [{
 cmpwi 7,4,0x24                  # $(
 beqlr
 lbzu 4,1(3)
 beq 1,5f
 beq 6,4f
 bne 7,3b
 cmpwi 4,0x28
 bne 3b
 b 8f
4: cmpwi 4,0x7b
 bne 3b
 b 8f
5: addi 5,4,-0x30                # ^0 to ^7 are fixed colours
 cmplwi 5,7
 ble 3b
8: mtlr 26
 cmpwi 1,-1                      # -> ne
9: blr

# 7af800: r4 = a horizontal list, r8 = Lua state
 .globl ls_entry
ls_entry: lwz 9,168(4)
 lwz 0,12(4)
 lwz 10,204(4)
 lwz 11,180(4)                   # first element
 andi. 0,0,2
 cmpwi 1,9,0
 cmpwi 6,10,0
 beq 7f                          # the list is not settled
 bne 6,7f                        # it is animated
 beq 1,1f
 lwz 0,12(9)
 andi. 0,0,2
 beq 7f                          # the element above it is not settled
1: cmpwi 11,0
 li 12,0
 beqlr                           # empty: nothing to do
2: ld 0,8(11)
 lwz 9,204(11)                   # animation
 lwz 10,180(11)                  # children
 cmpdi 6,0,0
 or 12,12,0
 bge 6,21f
 sldi 0,0,1
 cmpdi 6,0,0
 ld 0,8(11)
 bge 6,4f                        # marked, but not as an element of this list
21: 
 or 9,9,10
 nor 0,0,0
 lwz 10,188(11)                  # update function: none or text
 rlwinm 0,0,0,30,31              # settled and arranged
 lwz 11,176(11)
 or 9,9,0
 cmpwi 1,10,0
 cmpwi 9,0
 xoris 10,10,0xde
 bne 4f
 cmplwi 10,0x47c8
 beq 1,3f
 bne 4f
3: cmpwi 11,0
 bne 2b
 cmpdi 12,0                      # all elements are settled
 bgelr                           # and all of them in the old game as well: nothing to do
 li 0,2
 mr 12,4
 mflr 11
 bl st_above
 mtlr 11
 bne 4f
 cmpwi 0,0
 lwz 10,284(12)                  # number of this walk
 lwz 9,284(4)                    # number of the last walk that came here
 beq 4f                          # an element above is not settled
 subf 9,9,10
 cmpwi 9,1
 bne 4f                          # the walk before this one did not come here
 stw 10,284(4)                   # nothing can have changed without a notice
 blr
4: mflr 0                        # some element is not settled: the old code, and does it change anything?
 stdu 1,-FR(1)
 std 0,FR+16(1)
 std 26,112(1)
 std 27,120(1)
 std 28,128(1)
 std 29,136(1)
 std 30,144(1)
 std 31,152(1)
 lwz 12,180(4)
 mr 28,4
 mr 30,8
 bl st_all
 mr 12,4
 bl st_above
 bne 6f
 lwz 11,180(4)
 addi 12,1,168-8
 li 9,MAX
5: lwz 0,192(11)
 li 10,36                        # all bytes of the elements
 bl st_plain
 bne 6f
 addi 26,11,-8
 mtctr 10
 lwz 11,176(11)
 cmpwi 11,0
51: ldu 0,8(26)
 stdu 0,8(12)
 bdnz 51b
 addi 9,9,-1
 beq 52f
 cmpwi 9,0
 bne 5b
 b 6f                            # too many
52: lwz 27,180(4)
 bl ls_old
 lwz 0,180(28)
 lwz 31,180(28)
 cmpw 0,27
 addi 29,1,168-8
 bne 8f
53: li 10,36
 addi 26,31,-8
 mtctr 10
54: ldu 0,8(26)
 ldu 9,8(29)
 cmpd 0,9
 bne 8f
 bdnz 54b
 lwz 31,176(31)
 cmpwi 31,0
 bne 53b
 mr 31,27
55: lwz 0,12(31)
 lwz 9,188(31)
 andi. 0,0,2
 xoris 9,9,0xde
 bne 56f                         # settled anyway
 lwz 0,204(31)
 cmplwi 9,0x47c8
 cmpwi 1,0,0
 bne 56f
 bne 1,56f
 lwz 9,180(31)
 lwz 0,12(31)
 rlwinm 0,0,0,29,29
 or. 9,9,0
 bne 56f
 bl st_text
 bne 56f
 ld 3,8(31)
 li 4,3
 ori 3,3,2
 rldimi 3,4,62,0
 std 3,8(31)
56: lwz 31,176(31)
 cmpwi 31,0
 bne 55b
 mr 12,28
 bl st_above
 lwz 0,284(12)                   # number of this walk
 stw 0,284(28)
 b 8f
6: bl ls_old
8: ld 0,FR+16(1)
 ld 26,112(1)
 ld 27,120(1)
 mtlr 0
 ld 28,128(1)
 ld 29,136(1)
 ld 30,144(1)
 ld 31,152(1)
 addi 1,1,FR
 blr
7: mflr 11
 lwz 12,180(4)
 bl st_all
 mtlr 11
ls_old: stdu 1,-224(1)
 b a7af804
