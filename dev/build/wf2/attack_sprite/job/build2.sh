#!/bin/sh
# build2.sh name: compiles run/<name>.sh and the loop version (after mkfx.py wrote it)
R=@BO3_WSL@/build/wf2/attack_sprite/job/run; sed "s#\.\./jobsim\.c#../jobloop.c#; s#-o \$W/$1 #-o \$W/${1}_loop #; s#ls -la \$W/$1\$#ls -la \$W/${1}_loop#" $R/$1.sh > $R/${1}_loop.sh; sh $R/${1}_loop.sh
