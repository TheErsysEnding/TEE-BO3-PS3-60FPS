# join.S: no code, only the format of a part needs a file.  The part changes three words of the SPE program r_draw_depth (they lie in the data of the executable, exe address = bc8280 + program address):
#   bc9ed4 (program 1c54)  or $10,$15,$96 -> or $10,$15,$15     a new batch only when the index list is not continued (word of the agent shadow)
#   bc9ea4 (program 1c24)  ceqi $11,$26,0 -> rotmi $11,$99,-14  not 0 as soon as the batch has 16384 triangles or more
#   bc9eac (program 1c2c)  nor $22,$11,$11 -> or $22,$26,$11    ... then a new batch begins too: at most 16383 + 65535 = 81918 triangles = 987 words of commands, the job's buffer has 1020
.text
.globl join_nothing
join_nothing:
    blr
