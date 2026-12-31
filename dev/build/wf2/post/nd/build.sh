# build.sh: data + part (no console)
export PYTHONIOENCODING=utf8 OPENBLAS_NUM_THREADS=1
cd @BO3@/build/wf2/post/nd && python mknd.py "$@" && cd @BO3@ && BUILD=bo3zmt35s python src/partlive.py build/wf2/post/nd/part/part_ndz.json 2>&1 | cut -c1-330
