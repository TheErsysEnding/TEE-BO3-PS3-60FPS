#!/bin/sh
cd @BO3_WSL@/build/wf2/post/sim
echo "@@0"; ./rsxsim ../../../../logs/snap/frame2/frame.cmd -t 6 -steps 45 -skip 45:0-12,14 -both -fp e9773c944b91f510=p/z0.fp 2>&1 | grep -a "differ\|RESULT\|unknown"
echo "@@1"; ./rsxsim ../../../../logs/snap/frame2/frame.cmd -t 6 -steps 23 -fp 75cc4e6cb5b92047=p/z1.fp 2>&1 | grep -a "differ\|RESULT\|unknown"
echo "@@2"; ./rsxsim ../../../../logs/snap/frame2/frame.cmd -t 6 -steps 45 -skip 45:0-12,14 -both -fp e9773c944b91f510=p/z2.fp 2>&1 | grep -a "differ\|RESULT\|unknown"
echo "@@3"; ./rsxsim ../../../../logs/snap/frame2/frame.cmd -t 6 -steps 45 -skip 45:0-12,14 -both -fp e9773c944b91f510=p/z3.fp 2>&1 | grep -a "differ\|RESULT\|unknown"
echo "@@4"; ./rsxsim ../../../../logs/snap/frame3/frame.cmd -t 6 -steps 45 -skip 45:0-12,14 -both -fp e9773c944b91f510=p/z4.fp 2>&1 | grep -a "differ\|RESULT\|unknown"
echo "@@5"; ./rsxsim ../../../../logs/snap/frame3/frame.cmd -t 6 -steps 23 -fp 75cc4e6cb5b92047=p/z5.fp 2>&1 | grep -a "differ\|RESULT\|unknown"
echo "@@6"; ./rsxsim ../../../../logs/snap/frame3/frame.cmd -t 6 -steps 45 -skip 45:0-12,14 -both -fp e9773c944b91f510=p/z6.fp 2>&1 | grep -a "differ\|RESULT\|unknown"
echo "@@7"; ./rsxsim ../../../../logs/snap/frame3/frame.cmd -t 6 -steps 45 -skip 45:0-12,14 -both -fp e9773c944b91f510=p/z7.fp 2>&1 | grep -a "differ\|RESULT\|unknown"
