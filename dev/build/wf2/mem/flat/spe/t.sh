export PYTHONIOENCODING=utf8; cd @BO3@/build/wf2/mem/flat/spe; rm -f spe_frame2.bin spe_frame3.bin
MSYS_NO_PATHCONV=1 wsl -e sh @BO3_WSL@/build/wf2/mem/flat/spe/all.sh prof=1 "$@" </dev/null 2>&1 | grep -v "blocks.*kept 0" | cut -c1-170 | grep -v "^list.*  [0-9][0-9]\.[0-9] us"
cd ..; for r in frame2 frame3; do [ -f spe/spe_$r.bin ] && python cmp.py $r spe/spe_$r.bin | grep -v before; done; cd spe
