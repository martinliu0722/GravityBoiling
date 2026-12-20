/* ==================== [9/17] myglobal.h ==================== */
#ifndef MYGLOBAL_H
#define MYGLOBAL_H

/* !Cannot rename "global.h" as it is already used by Fluent! */

#include "udf.h"    /* UDF header file */
#include "sg.h"     /* face operations */
#include "sg_ls.h"  /* level set function */
#include "hdfio.h"  /* hdf5 file I/O */
#include "math.h"   /* math library */

/*-----------------------------------+
| Global variables                   |
+------------------------------------*/
/* Constant values */
#define pico  1.0e-12
#define nano  1.0e-9
#define micro 1.0e-6
#define mega  1.0e+06
#define exa   1.0e+18

/*
 * Fluent calculation domain info
 * Check carefully before loading the UDF or you will get a fatal ERROR!
 */
#define FLUID_ID 1314 /* Fluid zone ID: Case-3_half_plate (was 35 run-machine case-01_test, 51476 case-2_R134a, 894 water) */
/*
 * Last config review: 2026-11-28 (FLUID_ID -> 35; LEE_CAP_RATE own-cap ceiling).
 * 2026-12-07: FLUID_ID -> 1314 for Case-3_half_plate (setup_case3_8595.jou).
 * Comment refresh: 2026-12-07 (comment text only, no macro value changed).
 */

/*
 * Phase indices.
 * MUST match the Fluent Phases panel: the LIQUID is the PRIMARY phase
 * (index 0) and the VAPOUR is the SECONDARY phase (index 1) in the user case.
 * The mixture VOF is alpha_gas; alpha_liq = 1 - alpha_gas.  Getting this
 * backwards flips the sign of every mass source.
 */
#define gas_phase_index 1
#define liq_phase_index 0

/* Fluid properties */

/*
 * Working-fluid switch (compile-time).
 * 1 = R134a: fluidprops_sat() supplies the saturation state.  The default
 *     R134A_PROPERTY_MODE=1 (r134a_props_config.h) returns the rated
 *     480000 Pa constants for every cell; mode 0 interpolates the 31-row
 *     CoolProp table at each cell's absolute pressure C_P + op_press.  The
 *     nominal macros below are the same rated state (rounded) and feed only
 *     dt_max and the Debug prints.
 * 0 = water: the original v2.3 constants; the water path stays numerically
 *     identical to v2.3 for regression (indirection macros expand 1:1).
 */
#ifndef FLUID_R134A
#define FLUID_R134A 1
#endif

#if !FLUID_R134A
/* --- Water --- */
#define M 18.0e-3         /* molecular weight of water (kg/mol) */
#define T_SAT 373.15      /* Saturated temperature of water @1atm */
#define T_REF 298.15      /* Reference temperature of water (K) */
#define LAT_HT 2.26e6     /* Latent heat of water evaporation @1atm */
#define RHO_l 958.4       /* Density of water (kg/m3, @100C) */
#define RHO_g 0.597       /* Density of vapor (kg/m3, @100C) */
#define LAMBDA_l 0.679    /* Thermal conductivity of water [W/(m.K)] */
#define LAMBDA_g 0.025    /* Thermal conductivity of vapor [W/(m.K)] */
#define LAMBDA_s 148.0    /* Thermal conductivity of silicon [W/(m.K)] */
#define CP_l 4220.0       /* specific heat of liquid [J/(kg.K), @100C] */
#define CP_g 2030.0       /* specific heat of gas [J/(kg.K), @100C] */
#define SEGMA 0.059       /* Surface tension @ 100C water (N/m) */
#else
/* --- R134a (nominal saturation constants @ p_abs = 480000 Pa, CoolProp 6.7.0) --- */
#define M 0.102032        /* molecular weight of R134a (kg/mol) */
#define T_SAT 287.61      /* saturation temperature @480000 Pa abs (K) */
#define T_REF 298.15      /* Reference temperature (K, shared with water) */
#define LAT_HT 187048.0   /* latent heat of vaporization @480000 Pa abs (J/kg) */
#define RHO_l 1245.31     /* saturated liquid density (kg/m3) */
#define RHO_g 23.3564     /* saturated vapor density (kg/m3) */
#define LAMBDA_l 0.0856804 /* saturated liquid thermal conductivity (W/(m.K)) */
#define LAMBDA_g 0.012812  /* saturated vapor thermal conductivity (W/(m.K)) */
#define LAMBDA_s 148.0     /* Thermal conductivity of silicon [W/(m.K)] */
#define CP_l 1385.02       /* saturated liquid specific heat (J/(kg.K)) */
#define CP_g 969.1         /* saturated vapor specific heat (J/(kg.K)) */
#define SEGMA 0.00943477   /* surface tension @480000 Pa abs (N/m) */
#endif

/* Interface detection threshold (Lee model) */
#define VOF_CUTOFF 1e-2 /* Threshold for cutting pure liquid/gas phase */

/*
 * Lee phase change model (v2.0, GLOBAL)
 *
 * The mass source is the volumetric Lee relaxation law, applied in EVERY cell:
 *   evaporation   mdot = +R * alpha_l * RHO_l * (T - T_SAT) / T_SAT  (T >= T_SAT)
 *   condensation  mdot = -R * alpha_g * RHO_g * (T_SAT - T) / T_SAT  (T < T_SAT)
 * Pure liquid cells get the evaporation branch, pure vapor cells the
 * condensation branch, interface cells the full (both-alpha) sharp source
 * which is then smeared by the Hardt redistribution.  The rate constants R
 * have units 1/s; because Lee has no interface-area notion the total transfer
 * scales with the interface-band thickness ~ dx*A, so R must be re-calibrated
 * when the mesh changes (R ~ 1/dx).
 */
#define LEE_Re 100.0         /* evaporation coefficient (1/s), interface AND pure-liquid cells */
#define LEE_Rc 100.0         /* condensation coefficient (1/s), interface AND pure-vapor cells */
#define LEE_MAX_DALPHA 0.05  /* per-step cap on the own-source vapor VOF change in PURE cells (1.0 disables) */

/*
 * Absolute own-source ceiling (R134a path ONLY; the water path is unchanged).
 * |S_own| <= LEE_CAP_RATE * rho_v [kg/(m3.s)] (equivalent to
 * d(alpha_v)/dt <= LEE_CAP_RATE).
 *
 * The per-step cap above is a stepwise limiter:
 *   |S_own| <= LEE_MAX_DALPHA * rho_v / dt.
 * When the CFL controller collapses dt on a bad cell or a startup transient,
 * that cap grows as 1/dt (dt = 1e-8 -> ~1.2e8 kg/(m3.s)) and turns into an
 * amplifier: spike -> dt smaller -> cap larger -> bigger spike.  This fixed-rate
 * ceiling bounds the own source so one cell can never inject an absurd mass
 * flux at small dt.  1000 1/s is ~5-11x the largest credible Lee rate at R=100
 * (R * rho_l * dT / T_sat for dT = 5...10 K) and ~5e3x below the collapsed-dt
 * cap, so it never touches normal boiling while it breaks the feedback loop.
 * Tune down if a run still spikes.
 */
#define LEE_CAP_RATE 1000.0 /* absolute own-source rate ceiling (1/s); R134a only */

/*
 * R134a per-cell own-source cap: MIN(per-step VOF limiter, absolute rate ceiling).
 *
 *   dt > 0: min(LEE_MAX_DALPHA * rho_v / dt, LEE_CAP_RATE * rho_v)
 *   dt <= 0 (no valid dt yet): LEE_CAP_RATE * rho_v (ceiling is dt-independent)
 *
 * Defined here (a header) so phasechange_macro_interface.c keeps its exact line
 * count versus the water baseline: the water .text must stay byte-identical, and
 * PRF_GRSUM1 embeds LINE (DEBUG_FILE_LINE__) in its reduction calls.
 */
#define OWN_CAP_R134A(rho_v, dt) \
    (((dt) > 0.0 && (LEE_MAX_DALPHA * (rho_v) / (dt)) < (LEE_CAP_RATE * (rho_v))) \
         ? (LEE_MAX_DALPHA * (rho_v) / (dt)) \
         : (LEE_CAP_RATE * (rho_v)))

/*
 * Dual-channel Hardt smear (v2.1): the pooled interface source is split into a
 * non-negative evaporation part and a non-negative condensation part, each
 * smeared through its own UDS field (uds_smear_evap / uds_smear_cond) and
 * redistributed PER CHANNEL.  Keeping both channels non-negative makes every
 * reservoir capacity a sum of non-negative terms, so simultaneous evaporation
 * and condensation (subcooled boiling) can never cancel inside a denominator.
 */
#define SMEAR_EPS 1.0e-14        /* floor on channel pools and reservoir capacities (kg/s) */
#define COND_SWITCH_EPS 1.0e-20  /* condensation pool above this arms the cond-channel flag */
#define UDS_FIELD_MAX 1.0e8      /* clamp cap for the smeared UDS fields [kg/(m3.s)] */

/* For calculation */
/*
 * P1: these macros are FALLBACK DEFAULTS + the P3 health report baseline.
 * The measured values live in dxf_min_global/dxf_max_global (main.c), set by
 * global_cell_scale() in the first DEFINE_ADJUST.  Refreshed 2026-11-16 to the
 * values measured on the current harmonica-tube case mesh (@mesh report of the
 * 2026-11-15 test-1 runs): the first DEFINE_DELTAT (dt seed) runs before the
 * first DEFINE_ADJUST, so it still sees these macros.
 */
#define dxf_min 12.83e-6      /* reference minimum cell size in fluid domain (m), fallback default (measured 1.283248e-5) */
#define dxf_max 53.8e-6       /* reference maximum cell size in fluid domain (m), fallback default (measured 5.38e-5) */
#define CFL_WITH 0.5          /* CFL condition with interface */
#define CFL_WO 0.5            /* CFL condition without interface */
#define CSF_CTRL 1.2          /* surface-tension (CSF) dt relaxation factor (-), tune 0.5...2 */
#define DT_MAX_GLOBAL 0.1     /* global hard cap on dt (s) */

/*
 * First-step dt seed fraction (dt-seed feature): when a transient starts
 * without a trustworthy dt (fresh run after Initialize, a Times struct that was
 * never HDF5-loaded, a non-positive dt, or a dt above the live branch cap),
 * the first DEFINE_DELTAT seeds dt = DT_SEED_FRAC * dt_max (the hard CSF cap,
 * mesh-adaptive) and the CFL controller then raises dt from there.  The seed
 * deliberately ignores vofmin because the first DEFINE_DELTAT precedes the
 * first DEFINE_ADJUST, so vofmin may still be stale.
 */
#define DT_SEED_FRAC 0.8      /* first-step dt = DT_SEED_FRAC * dt_max (-) */

/* Define UDS names (2 UDSs, indices 0...1; the level-set backup fields were removed in v2.1) */
extern int uds_smear_evap; /* 0: smeared evaporation source field phi_evap (kept >= 0) */
extern int uds_smear_cond; /* 1: smeared condensation source field phi_cond (kept >= 0) */

/* Define UDM names (10 UDMs, indices 0...9; Fluent UDM count must be >= 10) */
extern int udm_mdot_int;     /* 0 sharp SIGNED Lee interface source, interface cells only [kg/(m3.s)] */
extern int udm_mdot_int_l;   /* 1 redistributed liquid-side source, both channels summed (signed) */
extern int udm_mdot_int_v;   /* 2 redistributed vapor-side source, both channels summed (signed) */
extern int udm_edot_liq;     /* 3 fluid energy source [W/m3] (diagnostic) */
extern int udm_dxf;          /* 4 local cell size cache (m) */
extern int udm_mdot_own;     /* 5 own Lee source in pure cells (post-limiter) [kg/(m3.s)] */
extern int udm_mdot_evap_v;  /* 6 evaporation channel, vapor-side deposit (>= 0) [kg/(m3.s)] */
extern int udm_mdot_cond_v;  /* 7 condensation channel, vapor-side deposit (<= 0) [kg/(m3.s)] */
extern int udm_mdot_evap_l;  /* 8 evaporation channel, liquid-side deposit (<= 0) [kg/(m3.s)] */
extern int udm_mdot_cond_l;  /* 9 condensation channel, liquid-side deposit (>= 0) [kg/(m3.s)] */

/* Cell scale globals (defined in main.c, measured once in the first DEFINE_ADJUST) */
extern real dxf_min_global; /* measured minimum cell size in fluid domain (m); dxf_min macro is the fallback default */
extern real dxf_max_global; /* measured maximum cell size in fluid domain (m); dxf_max macro is the fallback default */
extern int dxf_ready;       /* 1 after global_cell_scale() has run (set on host AND nodes) */
extern real cflvel_global;  /* max over fluid cells of |vel|/dxf_cell (1/s): true worst-cell CFL velocity */
extern int smear_dirty;     /* 1 while the deposit UDMs (1/2 and 6...9) may still hold stale values (see main.c) */
extern real op_press;       /* case operating pressure (Pa), cached in ADJUST; mode 0 lookup needs ABSOLUTE pressure */

/*-----------------------------------------------+
| Define the global Domain and Thread pointers   |
+-----------------------------------------------*/
typedef struct GlobalPointers
{
    Domain *mix_domain;
    Thread *cell_th;
} GlobalPointers;

/* Initialize the pointers */

/*-----------------------------------+
| global functions                   |
+-----------------------------------*/
void global_pointers_init(GlobalPointers *gp);
void global_cell_scale(GlobalPointers *gp);
void get_maxmin(GlobalPointers *gp, real *umax, real *vofmin, real *cflvel);
real clamp_nonneg(real value, real upper);

#endif
