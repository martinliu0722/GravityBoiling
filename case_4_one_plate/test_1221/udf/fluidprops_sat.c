/* R134a saturated properties fixed at 480 kPa. Local pressure is diagnostic only. */
#include "fluidprops.h"
#include <math.h>
static long r134a_n_out_of_range = 0;
static long r134a_n_nonpos = 0;
static double r134a_p_seen_min = 1.0e300;
static double r134a_p_seen_max = -1.0e300;

void r134a_props_range_stats(long *n_out_of_range, long *n_nonpos,
                             real *p_min_seen, real *p_max_seen)
{
    if (n_out_of_range) *n_out_of_range = r134a_n_out_of_range;
    if (n_nonpos) *n_nonpos = r134a_n_nonpos;
    /* 0.0 = "no positive pressure seen yet" (sentinel guard). */
    if (p_min_seen)
        *p_min_seen = (r134a_p_seen_min < 0.5e300)
                          ? (real)r134a_p_seen_min
                          : (real)0.0;
    if (p_max_seen)
        *p_max_seen = (r134a_p_seen_max > -0.5e300)
                          ? (real)r134a_p_seen_max
                          : (real)0.0;
}


real r134a_tsat(real p_abs)
{
    (void)p_abs;
    return R134A_CONST_TSAT;
}

real r134a_hfg(real p_abs)
{
    (void)p_abs;
    return R134A_CONST_H_FG;
}

void fluidprops_sat(real p_abs, SatProps *sp)
{
    if (!isfinite(p_abs))
        Error("R134a: non-finite absolute pressure in diagnostic.\n");
    if (p_abs<R134A_TABLE_MIN || p_abs>R134A_TABLE_MAX) ++r134a_n_out_of_range;
    if (p_abs<=0) ++r134a_n_nonpos;
    else {
        if (p_abs<r134a_p_seen_min) r134a_p_seen_min=p_abs;
        if (p_abs>r134a_p_seen_max) r134a_p_seen_max=p_abs;
    }
    sp->p_sat = R134A_CONST_P_REF;
    sp->T_sat = r134a_tsat(p_abs);
    sp->h_fg = r134a_hfg(p_abs);
    sp->rho_l = R134A_CONST_RHO_L;
    sp->rho_v = R134A_CONST_RHO_V;
    sp->cp_l  = R134A_CONST_CP_L;
    sp->cp_v  = R134A_CONST_CP_V;
    sp->sigma = R134A_CONST_SIGMA;
}
