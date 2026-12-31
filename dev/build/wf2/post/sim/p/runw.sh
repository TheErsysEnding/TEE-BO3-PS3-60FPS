#!/bin/sh
cd @BO3_WSL@/build/wf2/sim
echo "@@frame2"; ./rsxsim ../../../logs/snap/frame2/frame.cmd -t 4 -fp e9773c944b91f510=../post/sim/p/w_fx.fp ee5ed89f758aca9c=../post/sim/p/w_cc.fp 75cc4e6cb5b92047=../post/sim/p/w_fz.fp 2>&1 | grep -a "differ\|RESULT\|unknown\|not found"
echo "@@frame3"; ./rsxsim ../../../logs/snap/frame3/frame.cmd -t 4 -fp e9773c944b91f510=../post/sim/p/w_fx.fp ee5ed89f758aca9c=../post/sim/p/w_cc.fp 75cc4e6cb5b92047=../post/sim/p/w_fz.fp 2>&1 | grep -a "differ\|RESULT\|unknown\|not found"
