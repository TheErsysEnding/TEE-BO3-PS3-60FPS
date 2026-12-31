#!/bin/sh
cd @BO3_WSL@/build/wf2/post/sim
echo "@@0"; ./rsxsim ../../../../logs/snap/frame1/frame.cmd -t 8 -steps 45 -skip 45:0-12,14 -both -fp e9773c944b91f510=p/0.fp 2>&1 | grep -a "differ\|RESULT\|unknown"
echo "@@1"; ./rsxsim ../../../../logs/snap/frame1/frame.cmd -t 8 -steps 45 -skip 45:0-12,14 -both -fp e9773c944b91f510=p/1.fp 2>&1 | grep -a "differ\|RESULT\|unknown"
echo "@@2"; ./rsxsim ../../../../logs/snap/frame1/frame.cmd -t 8 -steps 45 -skip 45:0-12,14 -both -fp e9773c944b91f510=p/2.fp 2>&1 | grep -a "differ\|RESULT\|unknown"
echo "@@3"; ./rsxsim ../../../../logs/snap/frame1/frame.cmd -t 8 -steps 45 -skip 45:0-12,14 -both -fp e9773c944b91f510=p/3.fp 2>&1 | grep -a "differ\|RESULT\|unknown"
echo "@@4"; ./rsxsim ../../../../logs/snap/frame1/frame.cmd -t 8 -steps 45 -skip 45:0-12,14 -both -fp e9773c944b91f510=p/4.fp 2>&1 | grep -a "differ\|RESULT\|unknown"
