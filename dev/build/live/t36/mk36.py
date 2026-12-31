"""mk36.py: moves the live parts and the lines of logs/queue.txt from the build bo3zmt35s to bo3zmt36s (all accepted processor parts built in; code of the build up to d43680, its work memory and the records of the
measuring tool up to 2c9e1c0).   Free for live parts there: code d43680..dc3600, work memory 2c9e200..2c9eb00 and 2c9ed00..2ca0000"""
import json, re, sys, os
B = '@BO3@/build/'; T = B + 'live/t36/'
MOVE = {  # new file: (old file, new at, new work, {text of a command: new text})
 'fxrain.json': ('wf2/fx/lit/pc/live/part.json', 'd4a000', '2c9e700', {'mcall d43114': 'mcall d4b114'}),
 'nd.json': ('wf2/post/nd/part/part_ndz.json', 'd58000', '2c9f000', {'2c9d000': '2c9f000', '2c9d460': '2c9f460'}),
 'ndmarks.json': ('wf2/fx/lit/pc/nd/part.json', 'd56800', '2c9ef80', {'2c9cf80': '2c9ef80', '2c9d000': '2c9f000'}),
 'job.json': ('wf1/r2_server/job/live_job.json', 'd4a000', '2c9e200', {}),
 'lamp.json': ('wf2/sim/lamp/part/part.json', 'dbe000', '2c9f000', {'2c9c000': '2c9f000'}),
 'dbt.json': ('wf2/fx/lit/pc/dbt/live/part.json', 'd4a000', '2c9e700', {'mcall d43594': 'mcall d4b594'}),
}
def files():
    for n, (o, at, wk, _) in MOVE.items():
        J = json.load(open(B + o)); J['at'] = at; J['work'] = wk; J['note'] = 'copy of %s for bo3zmt36s' % o; json.dump(J, open(T + n, 'w', newline='\n'), indent=1)
def line(x):
    for n, (o, at, wk, R) in MOVE.items():
        if '../build/' + o in x:
            x = x.replace('../build/' + o, '../build/live/t36/' + n)
            for a, b in R.items(): x = x.replace(a, b)
    return x.replace('BUILD=bo3zmt35s', 'BUILD=bo3zmt36s')
if __name__ == '__main__': files(); print('ok')
