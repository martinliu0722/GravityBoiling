#ifndef R134A_PROPS_CONFIG_H
#define R134A_PROPS_CONFIG_H

/* Recompile after changing this switch.
 * 0: fixed saturation at 480 kPa. 1: Tsat and hfg follow local absolute pressure.
 * Both modes use the same UDM layout and constant densities and heat capacities. */
#ifndef R134A_VARIABLE_SAT
#define R134A_VARIABLE_SAT 0
#endif
#if R134A_VARIABLE_SAT != 0 && R134A_VARIABLE_SAT != 1
#error "R134A_VARIABLE_SAT must be 0 or 1"
#endif

#define R134A_CONST_P_REF 480000.0

#define R134A_DIAG_SAMPLE_STRIDE 1000

#define R134A_CONST_TSAT 287.6125954290789

#define R134A_CONST_RHO_L 1245.306401341535

#define R134A_CONST_RHO_V 23.356242873150087

#define R134A_CONST_H_FG 187046.02925581532

#define R134A_CONST_CP_L 1385.0256017690294

#define R134A_CONST_CP_V 969.1065984443067

#define R134A_CONST_SIGMA 0.009434311655499877

#define R134A_TABLE_MIN 100000.0
#define R134A_TABLE_MAX 2000000.0
#include "udf.h"
typedef struct { real p_sat, T_sat, h_fg; } SatProps;
void fluidprops_sat(real p_abs, SatProps *sp);
real r134a_tsat(real p_abs);
real r134a_hfg(real p_abs);
void r134a_props_range_stats(long *, long *, real *, real *);
#endif
