#!/bin/sh
sh @BO3_WSL@/build/wf2/mem/flat/spe/build.sh || { echo BUILD FAILED; exit 1; }
sh @BO3_WSL@/build/wf2/mem/flat/spe/go.sh "$@"
