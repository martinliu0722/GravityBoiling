/* ==================== [15/17] times_control_dt.c ==================== */
#include "times.h"

/*
 * Header: times.h
 * Name: times_control_dt
 * Function: CFL-based time step controller with a hard dt_max cap.
 *
 * Input parameters:
 * - time        : Times structure (current_dt, cfl_hist[], coef_inc / coef_dec,
 *                 nhist, istep_inc, current_step); current_dt is refreshed in place
 * - current_cfl : CFL number of the last step (cflvel_global * dt, see mydeltat)
 * - target_cfl  : CFL_WITH / CFL_WO from myglobal.h
 * - dt_max      : branch cap of this step (CSF-limited dt_max or DT_MAX_GLOBAL)
 *
 * Branches (first match wins):
 * 1. current_cfl >= target_cfl -> decrease dt by target/current, floored at
 *    coef_dec * dt and never above min(dt, dt_max);
 * 2. dt > dt_max (healthy CFL) -> fall straight to dt_max (the old rate floor
 *    could stay above the cap for many steps and blew up transient restarts);
 * 3. CFL history full, no exceedance, and at least 8 steps since the last
 *    increase -> gated increase, dt_new <= coef_inc * dt and <= dt_max.
 *
 * Notes:
 * - runs on the nodes only (#if !RP_HOST); mydeltat in main.c applies the final
 *   hard clamp on the host copy as well;
 * - the CFL history is a sliding window of CFL_HIST_SIZE values (times.h).
 *
 * Called by: DEFINE_DELTAT(mydeltat) in main.c.
 */
void times_control_dt(Times *time, real current_cfl, real target_cfl, real dt_max)
{
#if !RP_HOST
    if (time->nhist >= 0)
    {
        time->nhist++;
    }

    int nhist = time->nhist;

    /* When the history record is full, shift old data. */
    if (nhist == CFL_HIST_SIZE)
    {
        for (int ihist = 1; ihist < CFL_HIST_SIZE; ihist++)
        {
            real val = time->cfl_hist[ihist];
            time->cfl_hist[ihist - 1] = val;
        }
    }

    /* Store current CFL value. */
    time->cfl_hist[nhist - 1] = current_cfl;

    real d_t = time->current_dt;
    /* Message("@control_dt; current_dt = %f\n", d_t); */

    /* Adjust time step based on CFL. */
    if (current_cfl >= target_cfl)
    {
        real dt_new = MIN(dt_max, (target_cfl / current_cfl) * d_t);
        dt_new = MAX(time->coef_dec * d_t, dt_new);

        /*
         * The decrease rate floor must never push dt above the previous step
         * or above the cap: physics (dt_max) wins over descent smoothness.
         */
        dt_new = MIN(dt_new, MIN(d_t, dt_max));
        time->current_dt = dt_new;
        Message0("@control_dt; decrease dt: dt = %f\n", dt_new);
    }
    else if (d_t > dt_max)
    {
        /*
         * Above the cap with a healthy CFL: fall straight to the cap.  The old
         * MAX(coef_dec*d_t, dt_max) rate floor could stay above dt_max for many
         * steps (e.g. 1 ms -> 400 us -> 160 us ... against a CSF cap of ~1 us)
         * and blew up steady-field transient restarts.
         */
        real dt_new = MIN(d_t, dt_max);
        time->current_dt = dt_new;
        Message0("@control_dt; decrease dt: dt = %f\n", dt_new);
    }
    else if (nhist == CFL_HIST_SIZE)
    {
        int iexceed = 0;
        for (int ihist = 0; ihist < CFL_HIST_SIZE; ihist++)
        {
            if (time->cfl_hist[ihist] >= target_cfl)
            {
                iexceed = 1;
                break;
            }
        }

        if (iexceed == 0 && time->current_step >= time->istep_inc + 8)
        {
            real factor = target_cfl / (current_cfl + pico);
            real dt_new = MIN(time->coef_inc * d_t, factor * d_t);
            dt_new = MIN(dt_new, dt_max);
            if (dt_new > d_t)
            {
                time->current_dt = dt_new;
                time->istep_inc = time->current_step;
                Message0("@control_dt; increase dt: dt = %f\n", dt_new);
            }
        }
    }

    /* Maintain history record count. */
    if (nhist == CFL_HIST_SIZE)
    {
        time->nhist--;
    }
#endif /* !RP_HOST */
}
