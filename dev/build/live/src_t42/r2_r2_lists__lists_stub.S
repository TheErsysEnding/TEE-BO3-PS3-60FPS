# entries of lists.c : 3e8954 "b ls_sun" (was li r20,0; sun shadow list r27-1), 3e8e30 "b ls_cam" (was li r19,0; camera list)
 .text
 .align 4
 .globl ls_sun
ls_sun: mr 3,26              # bytes of the figures
 lis 5,0x1c1
 mr 4,28                     # how many
 lis 6,0x1bf
 addi 5,5,-0x49e0            # 1c0b620: bytes of the models
 li 7,1
 add 5,5,23
 lwz 6,0x461c(6)
 mr 8,31
 mr 9,30
 bl .ls_go
 li 18,0
 mr 31,3
 b a3e8a78
 .globl ls_cam
ls_cam: mr 3,26
 lis 5,0x1c1
 mr 4,28
 lis 6,0x1bf
 addi 5,5,-0x49e0
 mr 7,23                     # kind of the view
 add 5,5,27
 lwz 6,0x461c(6)
 mr 8,30
 mr 9,29
 bl .ls_go
 li 17,0
 mr 30,3
 b a3e8f54
