/* ==================== [4/17] global_clamp_nonneg.c ==================== */
#include "myglobal.h"

/*
 * Header: myglobal.h
 * Name: clamp_nonneg
 * Function: Clamp a scalar into [0, upper]; NaN maps to 0.
 *
 * Used on EVERY read of the two smeared UDS fields (uds_smear_evap /
 * uds_smear_cond).  The pure-diffusion UDS equations should keep both fields
 * non-negative, but discretization undershoots or a polluted field must never
 * leak into the reservoir capacities or the per-channel redistribution: a
 * single negative cell value could flip the sign of a renorm factor and
 * break mass conservation.
 *
 * Called by: phasechange_macro_interface (Pass 1 / Pass 2), vap_src, liq_src,
 * smear_src_evap, smear_src_cond (main.c).
 */
real clamp_nonneg(real value, real upper)
{
    if (value != value)
        return 0.0;  /* NaN guard */
    if (value < 0.0)
        return 0.0;
    if (value > upper)
        return upper;
    return value;
}
