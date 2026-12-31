cd @BO3@/build/wf2/attack_lamp || exit 1; export BUILD=bo3zmt35s PYTHONIOENCODING=utf8 OPENBLAS_NUM_THREADS=1
while ps -ef | grep -q "[a]ll2b.sh"; do sleep 2; done
python -u load.py > out_load.txt 2>&1
