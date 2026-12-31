# Task fire: what is added while the player shoots into the horde
Constant minigun fire (27 shots per second) adds 5 to 7 ms per picture on the main thread and 5 on the server: own shots 113ae8 1.5 to 2.0 ms (about 4 rays per shot on the client, 5 on the server, about 490 object tests per picture), physics of falling bodies 6753ac 1.0 -> 2.2 ms (waits for the SPE jobs nuge_physics and nuge_physics_collision, all six SPEs busy), prediction 1197c8 +0.4 to 1.2 (`src/patch/pred.c`), snapshot and events 1538a0 +0.9, HUD scripts 4597d8 +0.4 and layout 53deb4 +0.3, effect starts 28b3d0 (all new effects together cost 2.4 ms in the horde).
1. Hit search: vectorized pre-test (bounding spheres or boxes against the ray for all objects at once), the same ray calculated twice, the same object list built for each ray. On client and server (same functions?).
2. Physics: what does the main thread do itself, what does it wait for; can the waiting be used; is the SPE code (nuge_physics c48280, nuge_physics_collision c59f80, `src/spemods.py` shows them) slow for a simple reason; are bodies at rest calculated again and again?
3. Starting an effect on the PPE: what is expensive, is it done several times per hit.
4. When does the short prediction still fail with fire (TECHNIK.md, part pred), and is there an exact way to keep it.
Read `common_design.md`. Deliverables in build/wf1/fire/.
