/* ==================== [1/17] fluidprops.h ==================== */
#ifndef FLUIDPROPS_H
#define FLUIDPROPS_H

#include "udf.h"                  /* real and the Fluent runtime types */
#include "r134a_props_config.h"   /* rated-state constants (sole source) */

/*
 * Saturation properties of the working fluid at one ABSOLUTE pressure.
 * All values are SI, per unit mass where applicable.  The struct is filled
 * by fluidprops_sat() from the built-in R134a table (see fluidprops_sat.c).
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

/*
 * Fill *sp with the R134a saturation state at the given ABSOLUTE pressure.
 * T_sat and h_fg are pressure-dependent (spec 2026-12-14):
 *   - inside the 31-row CoolProp table (349659...886981 Pa): linear
 *     interpolation in pressure;
 *   - outside: Clausius-Clapeyron (T_sat) + Watson (h_fg) anchored at the
 *     nearest table end; p <= 0 returns the row-0 state (counted);
 *   - rho_l, rho_v, cp_l, cp_v, sigma: the rated 480 kPa constants
 *     (r134a_props_config.h), never pressure-dependent.
 * The struct fields are filled per call; no globals other than the range
 * counters read through r134a_props_range_stats().
 */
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
