#!/bin/sh
# fpcollect.sh: copies the results of the pixel test bench (time stamps of the chip, from queue line 40 on) into build/wf2/fpbench.txt for the agents
cd @BO3_SH@; O=build/wf2/fpbench.txt
{ echo "Test bench of the pixel instructions, console, chip 500 MHz, memory 650 MHz (src/fpbench.py, build/wf2/fpopt/bench2.py; sets and programs: 'python <script> list <set>')."
echo "Each test program replaces the edge smoothing pass (960x720 pixels). ms = time of the whole post-processing step, from the time stamps the chip writes; difference to the program 'init' (T0 + INI + END);"
echo "cycles per pixel = difference / 0.0576 ms (24 pipes, 500 MHz); behind it cycles per instruction (number of instructions added). Scatter about 0.003 ms = 0.05 cycles."
sed -n '/^== 40 20:17/,$p' logs/queue.log | grep -aE "^== .*(fpbench|bench2)|Takte je Pixel"; } > $O; wc -l $O
