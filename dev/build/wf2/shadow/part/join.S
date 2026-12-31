/* join: neighbouring surfaces of the world become one drawing command in the shadow maps.
 * The change itself is one word of the game's SPE program r_draw_depth (place bc9ed4 = program address 1c54):
 *   old  0838078a  or $10,$15,$96   new batch if the vertex base differs OR ANY SURFACE IS OPEN ALREADY ($96 = first surface of the batch, never 0)
 *   new  0823c78a  or $10,$15,$15   new batch only if the vertex base differs (the two next words still test the index position and the query mode)
 * No code of our own is needed; this file only keeps the part format happy. */
        .text
        .globl  sh_join
sh_join:
        nop
