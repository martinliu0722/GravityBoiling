/* ==================== [16/17] times_init.c ==================== */
#include "times.h"

/*
 * Header: times.h
 * Name: times_init
 * Function: initialize the Times structure
 *
 * Input parameters:
 * - times : pointer to the Times structure
 *
 * Notes:
 * - current_dt = 0.1 s is only a PLACEHOLDER: mydeltat (main.c) re-seeds dt
 *   from DT_SEED_FRAC * dt_max in the first DEFINE_DELTAT of a fresh run, so
 *   the placeholder never reaches the solver;
 * - coef_inc = 1.2 / coef_dec = 0.5 are the controller defaults that mydeltat
 *   also restores when it re-seeds dt from a zero or illegal Times struct;
 * - nodes only (#if !RP_HOST); the host copy stays untouched.
 *
 * Called by: DEFINE_INIT(patch) in main.c.
 */
void times_init(Times *times)
{
#if !RP_HOST
    times->physical_time = 0.0;
    times->nhist = 0;
    times->cfl_max = 0.0;
    times->coef_inc = 1.2;
    times->coef_dec = 0.5;
    times->istep_inc = 0;
    times->current_step = 0;
    times->current_dt = 0.1;
    memset(times->cfl_hist, 0, sizeof(times->cfl_hist));

    Message0("Times initialized successfully with dt=%.6f.\n", times->current_dt);
#endif /* !RP_HOST */
}
