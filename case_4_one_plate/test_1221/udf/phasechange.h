/* ==================== [10/17] phasechange.h ==================== */
#ifndef PHASECHANGE_H
#define PHASECHANGE_H

#include "myglobal.h"

/*-----------------------------------+
| Phase change model functions       |
+-----------------------------------*/
void phasechange_macro_interface(GlobalPointers *gp,
                                 real *renorm_evap_nl, real *renorm_evap_nv,
                                 real *renorm_cond_nl, real *renorm_cond_nv,
                                 real *mdot_int_all, real *mdot_int_evap_all,
                                 real *mdot_int_cond_all, real *mdot_own_all,
                                 real *mdot_l_all, real *mdot_v_all,
                                 real *denom_evap_l, real *denom_evap_v,
                                 real *denom_cond_l, real *denom_cond_v,
                                 real *smear_f_evap, real *smear_f_cond,
                                 int *cond_active, int *n_int);

#endif
