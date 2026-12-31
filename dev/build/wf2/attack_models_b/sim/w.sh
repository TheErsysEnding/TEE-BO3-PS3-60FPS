# w.sh args.. : go.sh in WSL
MSYS_NO_PATHCONV=1 wsl -e env SUF=$SUF BLOB=$BLOB EA=$EA sh @BO3_WSL@/build/wf2/attack_models_b/sim/go.sh "$@" </dev/null
