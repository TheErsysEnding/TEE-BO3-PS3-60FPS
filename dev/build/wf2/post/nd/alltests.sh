# alltests.sh: every offline test of the part (about 3 minutes)
export PYTHONIOENCODING=utf8 OPENBLAS_NUM_THREADS=1; cd @BO3@/build/wf2/post/nd
for a in fire "r20 fx3"; do python t_load.py $a > x_load.txt 2>&1; tail -1 x_load.txt | cut -c1-200; echo "right: $(grep -c 'right$' x_load.txt)"; grep -i "wrong \|False\|Error" x_load.txt | grep -v "right$"; done
for s in fire r20; do python t_want.py $s > x_want.txt 2>&1; grep -c right x_want.txt; grep "WRONG" x_want.txt | cut -c1-140; python t_stream.py $s 2>&1 | tail -2 | cut -c1-240; done
python t_copy.py | grep -c "game's\|the same: True"; python t_view.py | grep -i "wrong\|True" | cut -c1-160
cd lit; python t_job.py 2>&1 | cut -c1-300; python t_short.py 2>&1 | cut -c1-330; rm -f ../x_want.txt ../x_load.txt
