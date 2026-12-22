#ifndef MYGLOBAL_H
#define MYGLOBAL_H

#include "udf.h"
#include "sg.h"
#include "sg_ls.h"
#include "hdfio.h"
#include "math.h"

#define pico  1.0e-12

#define FLUID_ID 10

#define liq_phase_index 0

#define T_REF 298.15

/* Keep the original nominal CSF constants for identical time steps. */
#define RHO_l 1245.31
#define RHO_g 23.3564

#define SEGMA 0.00943477

#define VOF_CUTOFF 1e-2

#define LEE_Re 10.0
#define LEE_Rc 10.0
#define LEE_MAX_DALPHA 0.05

#define LEE_CAP_RATE 1000.0

#define OWN_CAP_R134A(rho_v, dt) \
    (((dt) > 0.0 && (LEE_MAX_DALPHA * (rho_v) / (dt)) < (LEE_CAP_RATE * (rho_v))) \
         ? (LEE_MAX_DALPHA * (rho_v) / (dt)) \
         : (LEE_CAP_RATE * (rho_v)))

#define SMEAR_EPS 1.0e-14
#define COND_SWITCH_EPS 1.0e-20
#define UDS_FIELD_MAX 1.0e8

/* Fallback in metres until the first mesh measurement. */
#define dxf_min 12.83e-6
#define dxf_max 53.8e-6
#define CFL_WITH 0.5
#define CFL_WO 0.5
#define CSF_CTRL 1.2
#define DT_MAX_GLOBAL 0.1

#define DT_SEED_FRAC 0.8

/* Preserve the saved case/data layout in both property modes. */
enum { uds_smear_evap=0, uds_smear_cond=1 };
enum {
    udm_mdot_int=0, udm_mdot_int_l, udm_mdot_int_v, udm_edot_liq,
    udm_dxf, udm_mdot_own, udm_mdot_evap_v, udm_mdot_cond_v,
    udm_mdot_evap_l, udm_mdot_cond_l, udm_tsat, udm_hfg, udm_p_sat,
    SAT_UDM_COUNT
};

extern real dxf_min_global;
extern real dxf_max_global;
extern int dxf_ready;
extern real cflvel_global;
extern int smear_dirty;
extern real op_press;

typedef struct GlobalPointers
{
    Domain *mix_domain;
    Thread *cell_th;
} GlobalPointers;

void global_pointers_init(GlobalPointers *gp);
void global_cell_scale(GlobalPointers *gp);
void get_maxmin(GlobalPointers *gp, real *umax, real *vofmin, real *cflvel);
real clamp_nonneg(real value, real upper);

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
