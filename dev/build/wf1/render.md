# Task render: the front end of the renderer on the main thread
d1e70 -> 41d668 costs 5.2 ms (calm), 6.9 (horde), 8.6 (horde with fire) per picture, about 3 of it waiting for jobs: r_sceneents, entity_offload_spu, r_dpvs_dynmodel, fx_update_portalled, fx_post_update, fx_marks_draw, postprocess. PPE jobs that the main thread runs itself while it waits: d1de8 1.07 ms (HUD drawing), e468c 0.95, e3734 0.81, 3e7508 0.73 (r_sceneents_dobj), 43dcfc 0.63 (r_dpvs_sceneent), 418784 r_add_draw_calls, 43dea4, 43e048, 43dd70.
1. Which chain of jobs decides how long it takes (critical path)? Reconstruct the dependencies (who waits for what: 192ec with counter and value, 61e640, queues e467d0..e46890, registration 967dec) and what the main thread could already do or start earlier.
2. The PPE jobs above: understand the loops, make them faster (VMX, fewer cache misses, no repeated work) or show how a job could become an SPE job (some have an SPE twin, type 2).
3. Own work of the main thread in 41d668 and below, sorting, list building, constants, command building.
Read `common_design.md`. Deliverables in build/wf1/render/.
