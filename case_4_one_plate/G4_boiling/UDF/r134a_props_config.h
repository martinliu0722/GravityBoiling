/* ==================== [12/17] r134a_props_config.h ==================== */
/*
 * r134a_props_config.h: R134a rated-state constant values
 *
 * Purpose: the SOLE source of the per-property constants used by
 * fluidprops_sat() (spec 2026-12-14-r134a-tsat-hfg-pressure).
 *
 * Only T_sat and h_fg are pressure-dependent; they are computed by
 * r134a_tsat() / r134a_hfg() in fluidprops_sat.c (31-row CoolProp table +
 * Clausius-Clapeyron/Watson extrapolation).  Every OTHER property (rho_l,
 * rho_v, cp_l, cp_v, sigma) is frozen at the rated state below, unchanged
 * by design.
 *
 * The property-mode switch was removed 2026-12-14 together with the
 * all-properties-constant mode; the constants below (including TSAT / H_FG)
 * remain as the rated-state reference and as the V1 comparison baseline.
 *
 * Rated state of the constants below:
 *   fluid : R134a
 *   state : saturation (Q = 0 liquid / Q = 1 vapour)
 *   p_abs : 480000 Pa (case operating pressure, see myglobal.h op_press /
 *           the 480 kPa nominal macros)
 *   source: CoolProp 6.7.0, PropsSI("P", 480000, "Q", 0|1, "R134a");
 *           h_fg = h(Q=1) - h(Q=0)
 * The values come from the same 480 kPa saturation state as the nominal
 * macros in myglobal.h (those macros are rounded to fewer digits, so they
 * agree to about 5 significant digits), so the rated constants and the
 * dt_max / Debug_message nominal constants stay consistent.
 */
#ifndef R134A_PROPS_CONFIG_H
#define R134A_PROPS_CONFIG_H

/*
 * Reference absolute pressure of the rated state [Pa abs].
 * Used as the anchor of the rated-state constants; fluidprops_sat()
 * stores the actual per-cell pressure in sp->p_sat.
 */
#define R134A_CONST_P_REF 480000.0

/*
 * Sample stride for the on-demand diagnostic r134a_props_report
 * (r134a_props_diag.c): print every Nth fluid cell.  1000 gives about 1200
 * rows on the 1.2M-cell reference mesh - sampling only, not a full per-cell
 * dump (user ruling 2026-12-14).
 */
#define R134A_DIAG_SAMPLE_STRIDE 1000

/* Saturation temperature at the rated state [K]. */
#define R134A_CONST_TSAT 287.6125954290789

/* Saturated liquid density at the rated state [kg/m3]. */
#define R134A_CONST_RHO_L 1245.306401341535

/* Saturated vapour density at the rated state [kg/m3]. */
#define R134A_CONST_RHO_V 23.356242873150087

/* Latent heat of vaporization at the rated state [J/kg]. */
#define R134A_CONST_H_FG 187046.02925581532

/* Saturated liquid specific heat capacity at the rated state [J/(kg K)]. */
#define R134A_CONST_CP_L 1385.0256017690294

/* Saturated vapour specific heat capacity at the rated state [J/(kg K)]. */
#define R134A_CONST_CP_V 969.1065984443067

/* Surface tension at the rated state [N/m]. */
#define R134A_CONST_SIGMA 0.009434311655499877

#endif /* R134A_PROPS_CONFIG_H */
