#!/bin/sh
# r.sh program snapshot output : environment INL, PARM, SHOW, POKE as in jobsim.c
cd @BO3_WSL@/build/wf2/attack_sprite/job/run; /tmp/atksprite/job/$1 @BO3_WSL@/logs/snap/$2/mem.bin /tmp/atksprite/job/$3.out 0 > /tmp/atksprite/job/$3.txt; grep "^#call\|^Typ\|kein\|Adresse\|Grenze" /tmp/atksprite/job/$3.txt | cut -c1-400 | tail -${4:-20}
