cd @BO3_WSL@/build/wf2/post/sim
mkdir -p dn2/o_game; ./rsxsim ../../../../logs/snap/frame2/frame.cmd -t 4 -steps 45 -skip 45:0-1 -both -mem c0f80000=dn2/scene.raw -mem c0610000=dn2/s610_game.raw -dump 45 -o dn2/o_game 2>&1 | tail -1 | cut -c1-200
mkdir -p dn2/o_A; ./rsxsim ../../../../logs/snap/frame2/frame.cmd -t 4 -steps 45 -skip 45:0-1 -both -mem c0f80000=dn2/scene.raw -mem c0610000=dn2/s610_A.raw -dump 45 -o dn2/o_A 2>&1 | tail -1 | cut -c1-200
mkdir -p dn2/o_B; ./rsxsim ../../../../logs/snap/frame2/frame.cmd -t 4 -steps 45 -skip 45:0-1 -both -mem c0f80000=dn2/scene.raw -mem c0610000=dn2/s610_B.raw -dump 45 -o dn2/o_B 2>&1 | tail -1 | cut -c1-200
mkdir -p dn3/o_game; ./rsxsim ../../../../logs/snap/frame3/frame.cmd -t 4 -steps 45 -skip 45:0-1 -both -mem c0f80000=dn3/scene.raw -mem c0610000=dn3/s610_game.raw -dump 45 -o dn3/o_game 2>&1 | tail -1 | cut -c1-200
mkdir -p dn3/o_A; ./rsxsim ../../../../logs/snap/frame3/frame.cmd -t 4 -steps 45 -skip 45:0-1 -both -mem c0f80000=dn3/scene.raw -mem c0610000=dn3/s610_A.raw -dump 45 -o dn3/o_A 2>&1 | tail -1 | cut -c1-200
mkdir -p dn3/o_B; ./rsxsim ../../../../logs/snap/frame3/frame.cmd -t 4 -steps 45 -skip 45:0-1 -both -mem c0f80000=dn3/scene.raw -mem c0610000=dn3/s610_B.raw -dump 45 -o dn3/o_B 2>&1 | tail -1 | cut -c1-200
