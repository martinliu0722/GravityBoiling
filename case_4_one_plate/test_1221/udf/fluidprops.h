/* ==================== [1/17] fluidprops.h ==================== */
#ifndef FLUIDPROPS_H
#define FLUIDPROPS_H

#include "udf.h"                  /* real and the Fluent runtime types */
#include "r134a_props_config.h"   /* rated-state constants (sole source) */

/*
 * Saturation properties of the working fluid at one ABSOLUTE pressure.
 * All values are SI, per unit mass where applicable.  The struct is filled
 * by fluidprops_sat() from the 480 kPa constants (see fluidprops_sat.c).
 */
typedef struct SatProps
{
    real p_sat;  /* absolute pressure the properties apply to (Pa) */
    real T_sat;  /* saturation temperature (K) */
    real rho_l;  /* saturated liquid density (kg/m3) */
    real rho_v;  /* saturated vapor density (kg/m3) */
    real h_fg;   /* latent heat of vaporization (J/kg) */
    real cp_l;   /* saturated liquid specific heat (J/(kg.K)) */
    real cp_v;   /* saturated vapor specific heat (J/(kg.K)) */
    real sigma;  /* surface tension (N/m) */
} SatProps;

#define R134A_TABLE_MIN 100000.0
#define R134A_TABLE_MAX 2000000.0
/* Pressure thresholds above are diagnostic only. p_sat is always 480 kPa. */
void fluidprops_sat(real p_abs, SatProps *sp);

/*
 * Standalone pressure -> property functions (pure math, no Fluent API).
 * Same formulas as inside fluidprops_sat(); r134a_props_diag.c calls them
 * directly.
 */
real r134a_tsat(real p_abs);  /* [K] */
real r134a_hfg(real p_abs);   /* [J/kg] */

/*
 * Solver-path range counters (accumulated in fluidprops_sat() only).
 * n_* = call counts since load/restart, NOT cell counts; p_*_seen are
 * observed bounds (0.0 = none yet).  NULL-safe.
 */
void r134a_props_range_stats(long *n_out_of_range, long *n_nonpos,
                             real *p_min_seen, real *p_max_seen);

#endif /* FLUIDPROPS_H */
