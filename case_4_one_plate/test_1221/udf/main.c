/* ==================== [8/17] main.c ==================== */
/*
 * ------------------------------------ Model assumptions ------------------------------------
 * Mass transfer uses the GLOBAL Lee model (v2.0):
 *   evaporation   mdot = +R * alpha_l * RHO_l * (T - T_SAT) / T_SAT  (T >= T_SAT)
 *   condensation  mdot = -R * alpha_g * RHO_g * (T_SAT - T) / T_SAT  (T < T_SAT)
 * is evaluated in EVERY fluid cell: pure liquid cells take the evaporation branch,
 * pure vapor cells the condensation branch, interface cells the full sharp source.
 * It replaced the Schrage/Tanasawa kinetic law of the v1.x builds; there is no
 * accommodation coefficient and no interface sharpening factor renorm_n (a
 * Schrage-only concept).  Because Lee scales with the interface-band volume
 * ~ dx*A, the coefficients LEE_Re/LEE_Rc must be re-calibrated when the mesh
 * changes (rough rule R ~ 1/dx).
 *
 * Cell classification by the VOF band:
 *   interface = VOF_CUTOFF <= vofl <= 1-VOF_CUTOFF,
 *   pure liquid = vofl > 1-VOF_CUTOFF,
 *   pure vapor = vofl < VOF_CUTOFF.
 *
 * Interface cells normally apply NOTHING locally: their signed sharp source is
 * split into an evaporation part (>= 0) and a condensation part (>= 0); each part
 * is smeared by its OWN UDS transport equation (uds_smear_evap / uds_smear_cond;
 * pure diffusion: set UNSTEADY and FLUX to NONE in the UDS dialog, keep Inlet
 * Diffusion active; both fields clamped >= 0) and re-applied in the pure phases
 * by the Hardt & Wondra redistribution, normalized PER CHANNEL so each phase
 * carries the full amount:
 *   sum(mdot_int_v * V) = +(evap_all - cond_all) = +mdot_int_all
 *   sum(mdot_int_l * V) = -(evap_all - cond_all) = -mdot_int_all
 *
 * If a channel guard is OFF while its pool is nonzero (one pure phase missing,
 * e.g. alpha_v capped below 1-VOF_CUTOFF), that channel FALLS BACK to applying
 * its sharp source directly in the interface cells (classic sharp Lee, same
 * LEE_MAX_DALPHA limiter as the own sources).  The energy source tracks the
 * APPLIED mass, with the latent heat charged to the DISAPPEARING-phase cell
 * (fix A: LAT_HT*(udm_mdot_evap_l - udm_mdot_cond_v - udm_mdot_own)):
 * evaporation cools the liquid it leaves, condensation heats the vapor it
 * leaves.  Smeared deposits are capped per cell at the own-source limiter and
 * mirror-rescaled, so the two phase integrals stay exact negatives (fix B).
 *
 * Pure cells add their OWN Lee source (udm_mdot_own, per-step cap
 * LEE_MAX_DALPHA) on top of the smeared interface source; the smear diffusion
 * coefficient scales with the local cell size (smear_diff).
 *
 * -----------------------------------------------------------------------------------------------
 * Note that the macros below are organized in the order of the Fluent calling sequence.
 *
 * Last source review: 2026-11-28 (R134a own-cap LEE_CAP_RATE; FLUID_ID -> 35 run machine).
 * Comment refresh: 2026-12-07 (rated-state property mode documented; no code changed).
 * ----------------------------------------------------------------------------------------------
 */
#include "myglobal.h"
#include "times.h"
#include "phasechange.h"
#include "fluidprops.h" /* SatProps + fluidprops_sat() for the R134a energy source */

/* Global variables */
real mdot_int_all = 0.0;      /* Signed integral of the sharp Lee interface source: evap - cond (kg/s) */
real mdot_int_evap_all = 0.0; /* Integral of the positive (evaporation) part of the sharp interface source (kg/s, >= 0) */
real mdot_int_cond_all = 0.0; /* Integral of the |negative| (condensation) part of the sharp interface source (kg/s, >= 0) */
real mdot_own_all = 0.0;      /* Integral of the pure-cell own Lee source over the fluid domain (kg/s, signed) */
real mdot_v_all = 0.0;        /* Integral of the redistributed vapor-side source (kg/s) */
real mdot_l_all = 0.0;        /* Integral of the redistributed liquid-side source (kg/s) */
real smear_f_evap = 1.0;      /* [fix B] fraction of the ARMED evaporation pool applied after the per-cell smear cap (1 = cap idle or fallback) */
real smear_f_cond = 1.0;      /* [fix B] same, condensation channel */
real renorm_evap_nl = 0.0;    /* Evaporation channel: Hardt normalization factor, liquid side */
real renorm_evap_nv = 0.0;    /* Evaporation channel: Hardt normalization factor, vapor side */
real renorm_cond_nl = 0.0;    /* Condensation channel: Hardt normalization factor, liquid side */
real renorm_cond_nv = 0.0;    /* Condensation channel: Hardt normalization factor, vapor side */
real denom_evap_l = 0.0;      /* Evaporation channel reservoir capacity, liquid side: sum_pure_liq(vofl*phi_evap*V) (kg/s, >= 0) */
real denom_evap_v = 0.0;      /* Evaporation channel reservoir capacity, vapor side: sum_pure_vap(vofv*phi_evap*V) (kg/s, >= 0) */
real denom_cond_l = 0.0;      /* Condensation channel reservoir capacity, liquid side: sum_pure_liq(vofl*phi_cond*V) (kg/s, >= 0) */
real denom_cond_v = 0.0;      /* Condensation channel reservoir capacity, vapor side: sum_pure_vap(vofv*phi_cond*V) (kg/s, >= 0) */
int CONDENSATION_ACTIVE = 0;  /* 1 while the condensation pool is nonzero (diagnostic switch) */
int smear_dirty = 1;          /*
                               * 1 while the smear deposit UDMs (1/2 and 6...9) may still hold nonzero
                               * values from the previous step or a loaded data file.  Set on library
                               * load and in DEFINE_INIT, cleared by the one-shot zeroing pass in
                               * phasechange_macro_interface when both channel pools are empty.
                               */
real umax = 0.0;              /* Initial value of max velocity in fluid domain (m/s) */
real vofmin = 1.0;            /* Initial value of min vof in fluid domain */
real dt_max = 0.0;            /* Initial value of max time step in fluid domain (s) */
int n_int = 0;                /* Interface cells (sharp-source pool) in the last ADJUST scan */

/*
 * P1 cell scale globals: measured ONCE in the first DEFINE_ADJUST by
 * global_cell_scale() (per-cell udm_dxf cache + global min/max reduction).
 * The dxf_min/dxf_max macros in myglobal.h stay as fallback defaults (library
 * load, first DELTAT before the first ADJUST) and as the P3 report baseline.
 * On the uniform reference mesh every cell has the same width, so the measured
 * values collapse to one constant (regression anchor).
 */
real dxf_min_global = dxf_min; /* measured min cell size in fluid domain (m) */
real dxf_max_global = dxf_max; /* measured max cell size in fluid domain (m) */
int dxf_ready = 0;             /* 1 after global_cell_scale() ran (host AND nodes) */
real cflvel_global = 0.0;      /* true worst-cell CFL velocity max(|vel|/dxf_cell) (1/s) */

/*
 * First-step dt seed state (see mydeltat): 0 after DEFINE_INIT (a fresh run must
 * re-seed the time step) or after a failed times_hdf5_load, 1 once a dt has
 * been seeded or successfully loaded from the data file.
 */
int dt_seeded = 0;
real op_press = 101325.0; /* case operating pressure (Pa, absolute); refreshed from RP variable "operating-pressure" in ADJUST. Pressure diagnostics use ABS_P = gauge C_P + op_press. */

/*
 * UDS names (2 UDSs, indices 0...1; the Fluent case must allocate >= 2.
 * The v2.0 level-set backup fields uds_lsfgx/y/z were removed.)
 */
int uds_smear_evap = 0; /* smeared evaporation source field phi_evap (kept >= 0) */
int uds_smear_cond = 1; /* smeared condensation source field phi_cond (kept >= 0) */

/*
 * UDM names (13 UDMs, indices 0...12).
 * The four diagnostic slots 3/5/6/7 of v2.x (apply-total reduction, VOF
 * gradient, interface flag, wall flag) were removed on 2026-11-25 and the
 * remaining slots renumbered.  Every live UDM is rewritten on the first
 * ADJUST (dxf is re-measured because DEFINE_INIT resets dxf_ready), so old
 * data files that still carry 14/15 UDM arrays load without stale-value
 * effects.
 */
int udm_mdot_int = 0;    /* sharp SIGNED Lee interface source, interface cells only [kg/(m3.s)] */
int udm_mdot_int_l = 1;  /* redistributed liquid-side source, both channels summed (signed) */
int udm_mdot_int_v = 2;  /* redistributed vapor-side source, both channels summed (signed) */
int udm_edot_liq = 3;    /* fluid energy source [W/m3] (diagnostic, not read by the code) */
int udm_dxf = 4;         /* local cell size cache 2*min|C_CENTROID-F_CENTROID| (m) */
int udm_mdot_own = 5;    /* own Lee source in pure cells, post-limiter [kg/(m3.s)] */
int udm_mdot_evap_v = 6; /* evaporation channel, vapor-side deposit (>= 0) [kg/(m3.s)] */
int udm_mdot_cond_v = 7; /* condensation channel, vapor-side deposit (<= 0) [kg/(m3.s)] */
int udm_mdot_evap_l = 8; /* evaporation channel, liquid-side deposit (<= 0) [kg/(m3.s)] */
int udm_mdot_cond_l = 9; /* condensation channel, liquid-side deposit (>= 0) [kg/(m3.s)] */

/* Declare structs */
GlobalPointers gp;
Times time;

/*-----------------------------------+
| User-defined memory names          |
+-----------------------------------*/
DEFINE_EXECUTE_ON_LOADING(udf_load, libname)
{
    if (N_UDM < SAT_UDM_COUNT) {
        Error("This build needs 13 mixture UDMs.\n");
        return;
    }
    Set_User_Memory_Name(udm_tsat, "frozen_Tsat_K");
    Set_User_Memory_Name(udm_hfg, "frozen_hfg_Jkg");
    Set_User_Memory_Name(udm_p_sat, "saturation_reference_Pa");
    Set_User_Memory_Name(udm_mdot_int, "mass_src_sharp_interface");
    Set_User_Memory_Name(udm_mdot_int_l, "mass_src_smeared_liquid");
    Set_User_Memory_Name(udm_mdot_int_v, "mass_src_smeared_vapor");
    Set_User_Memory_Name(udm_edot_liq, "energy_src_liquid");
    Set_User_Memory_Name(udm_dxf, "cell_size");
    Set_User_Memory_Name(udm_mdot_own, "mass_src_own");
    Set_User_Memory_Name(udm_mdot_evap_v, "mass_src_evap_vapor");
    Set_User_Memory_Name(udm_mdot_cond_v, "mass_src_cond_vapor");
    Set_User_Memory_Name(udm_mdot_evap_l, "mass_src_evap_liquid");
    Set_User_Memory_Name(udm_mdot_cond_l, "mass_src_cond_liquid");
}

/*-----------------------+
| For debug output       |
+-----------------------*/
DEFINE_ON_DEMAND(prime_saturation)
{
    real operating = 0.0;
#if !RP_NODE
    operating = RP_Get_Real("operating-pressure");
#endif
    host_to_node_real_1(operating);
#if !RP_HOST
    {
        Domain *domain = Get_Domain(1);
        Thread *th;
        cell_t c;
        SatProps sat;
        thread_loop_c(th,domain) {
            if (!FLUID_THREAD_P(th)) continue;
            begin_c_loop_int(c,th) {
                fluidprops_sat(ABS_P(C_P(c,th),operating),&sat);
                C_UDMI(c,th,udm_tsat)=sat.T_sat;
                C_UDMI(c,th,udm_hfg)=sat.h_fg;
                C_UDMI(c,th,udm_p_sat)=sat.p_sat;
            } end_c_loop_int(c,th)
        }
#if RP_NODE
        EXCHANGE_SVAR_MESSAGE(domain,(SV_UDM_I,SV_NULL));
#endif
        Message0("@sat primed after steady import\n");
    }
#endif
}

DEFINE_ON_DEMAND(Debug_message)
{
#if !RP_HOST
    /*
     * Summary of the last DEFINE_ADJUST state (node-0 print).
     * Use it as a quick smoke test after loading: a case with an interface
     * must show n_int > 0, and mdot_v_all/mdot_l_all must mirror
     * +mdot_int_all / -mdot_int_all (redistribution conservation).
     */
    Message0("@debug: t=%.6g dt=%.6g vofmin=%.6f umax=%.6f cflvel=%.6g\n",
             CURRENT_TIME, CURRENT_TIMESTEP, vofmin, umax, cflvel_global);
#if FLUID_R134A
    Message0("@debug: op_press=%.6g Pa (cached in ADJUST)\n", op_press);
#endif
    Message0("@debug: n_int=%d mdot_int_all=%.6e mdot_own_all=%.6e\n",
             n_int, mdot_int_all, mdot_own_all);
    Message0("@debug: mdot_int_evap_all=%.6e mdot_int_cond_all=%.6e cond_active=%d\n",
             mdot_int_evap_all, mdot_int_cond_all, CONDENSATION_ACTIVE);
    Message0("@debug: mdot_v_all=%.6e mdot_l_all=%.6e (expect +/-mdot_int_all while the smear cap is idle; mdot_l_all = -mdot_v_all always)\n",
             mdot_v_all, mdot_l_all);
    Message0("@debug: renorm_evap_nl=%.6e renorm_evap_nv=%.6e\n",
             renorm_evap_nl, renorm_evap_nv);
    Message0("@debug: renorm_cond_nl=%.6e renorm_cond_nv=%.6e\n",
             renorm_cond_nl, renorm_cond_nv);
    Message0("@debug: denom_evap_l=%.6e denom_evap_v=%.6e\n",
             denom_evap_l, denom_evap_v);
    Message0("@debug: denom_cond_l=%.6e denom_cond_v=%.6e\n",
             denom_cond_l, denom_cond_v);
    /*
     * Channel state: a nonzero pool with zero renorm means the channel guard
     * is OFF and the pooled sharp source falls back to in-cell application.
     */
    Message0("@debug: smear_fallback: evap=%d cond=%d (pool>SMEAR_EPS and renorm==0 -> sharp source applied in-cell)\n",
             (mdot_int_evap_all > SMEAR_EPS && renorm_evap_nv == 0.0) ? 1 : 0,
             (mdot_int_cond_all > SMEAR_EPS && renorm_cond_nv == 0.0) ? 1 : 0);
    /* [fix B] how much of each armed pool survived the per-cell smear cap */
    Message0("@debug: smear_cap: f_evap=%.6f f_cond=%.6f (applied/pool; 1 = cap idle or channel in fallback)\n",
             smear_f_evap, smear_f_cond);
    Message0("@debug: dxf_min_global=%.6e dxf_max_global=%.6e\n",
             dxf_min_global, dxf_max_global);
#endif
}

/*---------------------+
| Initialization       |
+---------------------*/
DEFINE_INIT(patch, domain)
{
    /* Initialize the GlobalPointers structure */
    global_pointers_init(&gp);

    /* Initialize the Times structure */
    times_init(&time);

    /* Reset the reported bookkeeping */
    n_int = 0;

    /*
     * [B] Arm the one-shot zeroing pass of the smear deposit fields: a fresh
     * Initialize zeroes every UDM below, but a data file read AFTER Initialize
     * can carry nonzero deposits from the previous run, and the empty-pool
     * shortcut in phasechange_macro_interface would otherwise keep them.
     * Plain scalar, runs identically on host and nodes.
     */
    smear_dirty = 1;

    /*
     * Re-arm the one-shot cell scale measurement so that a re-initialize
     * refills the udm_dxf cache in the next DEFINE_ADJUST.  Plain scalar,
     * runs identically on host and nodes (parallel-safe).
     */
    dxf_ready = 0;

    /*
     * Re-arm the first-step dt seed: a freshly initialized run must re-seed
     * the time step in the first DEFINE_DELTAT instead of trusting the
     * times_init placeholder (0.1 s) or a stale pre-restart value.  Plain
     * scalar, runs identically on host and nodes (parallel-safe).
     */
    dt_seeded = 0;

    cell_t cell;
    Thread *mix_th;

    thread_loop_c(mix_th, domain)
    {
        begin_c_loop_all(cell, mix_th)
        {
            C_UDMI(cell, mix_th, udm_mdot_int) = 0.0;
            C_UDMI(cell, mix_th, udm_mdot_int_l) = 0.0;
            C_UDMI(cell, mix_th, udm_mdot_int_v) = 0.0;
            C_UDMI(cell, mix_th, udm_edot_liq) = 0.0;
            C_UDMI(cell, mix_th, udm_dxf) = 0.0;
            C_UDMI(cell, mix_th, udm_tsat) = R134A_CONST_TSAT;
            C_UDMI(cell, mix_th, udm_hfg) = R134A_CONST_H_FG;
            C_UDMI(cell, mix_th, udm_p_sat) = R134A_CONST_P_REF;
            C_UDMI(cell, mix_th, udm_mdot_own) = 0.0;
            C_UDMI(cell, mix_th, udm_mdot_evap_v) = 0.0;
            C_UDMI(cell, mix_th, udm_mdot_cond_v) = 0.0;
            C_UDMI(cell, mix_th, udm_mdot_evap_l) = 0.0;
            C_UDMI(cell, mix_th, udm_mdot_cond_l) = 0.0;
        }
        end_c_loop_all(cell, mix_th)
    }
}

/*----------------------------+
| DEFINE_ADJUST              |
+----------------------------*/
DEFINE_ADJUST(adjust, mix_domain)
{
    /* Initialize the GlobalPointers structure */
    global_pointers_init(&gp);

#if FLUID_R134A
    /*
     * Cache the case operating pressure: Fluent's C_P is gauge pressure while
     * pressure diagnostics need absolute pressure.  RP variables live on the host (and
     * in serial); every node receives the host value through the broadcast
     * below.  All processes run ADJUST, so the send/receive pairing stays
     * consistent.
     */
#if !RP_NODE
    op_press = (real)RP_Get_Real("operating-pressure");
#endif
    host_to_node_real_1(op_press);
#endif

    /*
     * P1: measure the local cell length scale ONCE (first ADJUST only):
     * fills the udm_dxf cache, reduces dxf_min/dxf_max_global and prints the
     * @mesh health report.  global_cell_scale() sets dxf_ready on host AND
     * nodes, so every process enters this block together and the node_to_host
     * sync below stays paired (nodes send, host receives).
     */
    if (!dxf_ready)
    {
        global_cell_scale(&gp);
        node_to_host_real_1(dxf_min_global); /* host copy is advisory */
        node_to_host_real_1(dxf_max_global);
    }

    /* Calculate global parameters (P1: cflvel_global = true worst-cell CFL velocity). */
    get_maxmin(&gp, &umax, &vofmin, &cflvel_global);

    /*
     * Global phase change: Lee source in every cell (own sources in the pure
     * phases, pooled sharp source at the interface) + dual-channel Hardt
     * redistribution (evaporation / condensation split) into the pure phases.
     */
    /*
     * Frozen source: first_iteration is true only at the first iteration of a
     * time step, so the Lee sources are computed ONCE per step and then held
     * (UDMs + renorm factors) for the inner iterations.  The two smear UDS
     * equations then see a fixed source and can converge.  Same pattern as the
     * Legacy UDFs (if (first_iteration)).  get_maxmin() above is NOT frozen.
     */
    if (first_iteration)
    {
        phasechange_macro_interface(&gp, &renorm_evap_nl, &renorm_evap_nv,
                                    &renorm_cond_nl, &renorm_cond_nv,
                                    &mdot_int_all, &mdot_int_evap_all, &mdot_int_cond_all,
                                    &mdot_own_all, &mdot_l_all, &mdot_v_all,
                                    &denom_evap_l, &denom_evap_v, &denom_cond_l, &denom_cond_v,
                                    &smear_f_evap, &smear_f_cond,
                                    &CONDENSATION_ACTIVE, &n_int);
#if RP_NODE
        EXCHANGE_SVAR_MESSAGE(mix_domain,(SV_UDM_I,SV_NULL));
#endif
    }

    /*
     * P2: sync the host copies for DEFINE_DELTAT (in parallel the host also
     * runs mydeltat; the v1.x baseline never synced these, so the host kept
     * seeing the init values).  Collective: every process runs ADJUST.
     */
    node_to_host_real_1(vofmin);
    node_to_host_real_1(cflvel_global);
}

/*-----------------------------------------------------+
| DEFINE_SOURCE (mass source: gas phase)              |
+-----------------------------------------------------*/
DEFINE_SOURCE(vap_src, cell, gas_th, dS, eqn)
{
    Thread *cell_th = THREAD_SUPER_THREAD(gas_th);

    real mdot_v = 0.0;
    real phi_evap = 0.0;
    real phi_cond = 0.0;

    phi_evap = clamp_nonneg(C_UDSI(cell, cell_th, uds_smear_evap), UDS_FIELD_MAX);
    phi_cond = clamp_nonneg(C_UDSI(cell, cell_th, uds_smear_cond), UDS_FIELD_MAX);

    /*
     * Redistributed interface source (both channels summed) + own pure-cell Lee
     * source.  Positive for evaporation (vapor gains mass), negative for
     * condensation (vapor loses mass).
     */
    mdot_v = C_UDMI(cell, cell_th, udm_mdot_int_v) + C_UDMI(cell, cell_th, udm_mdot_own);

    /*
     * dS of the redistributed part, split by channel; the own part stays fully
     * explicit - it is capped per step by LEE_MAX_DALPHA, so it is bounded.
     */
    dS[eqn] = renorm_evap_nv * phi_evap - renorm_cond_nv * phi_cond;
    return mdot_v; /* kg/m3s */
}

/*--------------------------------------------------------+
| DEFINE_SOURCE (mass source: liquid phase)               |
+--------------------------------------------------------*/
DEFINE_SOURCE(liq_src, cell, liq_th, dS, eqn)
{
    Thread *cell_th = THREAD_SUPER_THREAD(liq_th); /* mix thread in fluid zone */

    real mdot_l = 0.0;
    real phi_evap = 0.0;
    real phi_cond = 0.0;

    phi_evap = clamp_nonneg(C_UDSI(cell, cell_th, uds_smear_evap), UDS_FIELD_MAX);
    phi_cond = clamp_nonneg(C_UDSI(cell, cell_th, uds_smear_cond), UDS_FIELD_MAX);

    /*
     * Redistributed interface source (both channels summed) - own pure-cell Lee
     * source.  Positive for condensation (liquid gains mass), negative for
     * evaporation (liquid loses mass).
     */
    mdot_l = C_UDMI(cell, cell_th, udm_mdot_int_l) - C_UDMI(cell, cell_th, udm_mdot_own);

    dS[eqn] = -1.0 * (renorm_evap_nl * phi_evap - renorm_cond_nl * phi_cond);
    return mdot_l; /* kg/m3s */
}

/*----------------------------------------------------+
| DEFINE_SOURCE (Fluid energy equation)               |
+----------------------------------------------------*/
DEFINE_SOURCE(liq_enrg_src, cell, cell_th, dS, eqn)
{
    real mdot_own = 0.0;   /* own pure-cell Lee source (signed) */
    real mdot_v_mac = 0.0; /* redistributed vapor-side source (incl. fallback) */
    real mdot_l_mac = 0.0; /* redistributed liquid-side source (incl. fallback) */
    real m_evap_l = 0.0;   /* [fix A] evaporation-channel liquid-side deposit (<= 0) */
    real m_cond_v = 0.0;   /* [fix A] condensation-channel vapor-side deposit (<= 0) */
    real temp = 0.0;
    real latent = 0.0;     /* [fix A] latent term, charged to the disappearing phase */
    real cp_terms = 0.0;
    real edot_fluid = 0.0;
/* Use the enthalpy frozen with the mass source, never the corrected pressure. */
#if FLUID_R134A
#define LAT_HT_C C_UDMI(cell, cell_th, udm_hfg)
#define CP_l_C R134A_CONST_CP_L
#define CP_g_C R134A_CONST_CP_V
#else
#define LAT_HT_C LAT_HT
#define CP_l_C CP_l
#define CP_g_C CP_g
#endif

    mdot_own = C_UDMI(cell, cell_th, udm_mdot_own);
    mdot_v_mac = C_UDMI(cell, cell_th, udm_mdot_int_v);
    mdot_l_mac = C_UDMI(cell, cell_th, udm_mdot_int_l);
    m_evap_l = C_UDMI(cell, cell_th, udm_mdot_evap_l);
    m_cond_v = C_UDMI(cell, cell_th, udm_mdot_cond_v);
    temp = C_T(cell, cell_th);
#if FLUID_R134A
    if (!isfinite(LAT_HT_C) || LAT_HT_C<=0.0) {
        Error("Energy source needs a valid frozen latent heat.\n");
        dS[eqn]=0.0;
        return 0.0;
    }
#endif

    /*
     * [fix A] Latent heat is charged to the cell of the DISAPPEARING phase:
     * evaporation cools the liquid-loss cells (m_evap_l <= 0 smeared deposit,
     * mdot_own > 0 own source in pure liquid), condensation heats the vapor-loss
     * cells (m_cond_v <= 0, mdot_own < 0 in pure vapor).  In a fallback
     * interface cell both deposits sit in the SAME cell, so this reduces to the
     * classic sharp Lee term - v2.2 fallback behavior is reproduced up to
     * round-off.
     *     latent = LAT_HT * (m_evap_l - m_cond_v - mdot_own)
     * Domain-summed this equals -LAT_HT * (applied vapor mass), the same
     * global budget as the old mdot_tot = mdot_v_mac + mdot_own form
     * (sum m_evap_l*V = -evap_applied, sum m_cond_v*V = -cond_applied):
     * only the DISTRIBUTION moves - off the pure-vapor cells
     * (rho_g*cp_g ~ 1.2e3 J/(m3.K) -> the 1 K temperature trap of the R=10
     * armed branch) onto the liquid cells that actually lose the mass
     * (rho_l*cp_l ~ 4.0e6; the cooling there self-limits the Lee source through
     * delta_T).
     */
    latent = LAT_HT_C * (m_evap_l - m_cond_v - mdot_own);

    /*
     * The phase mass sources seen by the continuity equations are
     *   vapor:   mdot_v_mac + mdot_own,
     *   liquid:  mdot_l_mac - mdot_own.
     * The sensible-heat correction tracks those, referenced to T_REF
     * (unchanged; independent of where the latent term sits).
     */
    cp_terms = (mdot_v_mac + mdot_own) * CP_g_C +
               (mdot_l_mac - mdot_own) * CP_l_C;
    edot_fluid = latent + cp_terms * (temp - T_REF);

    /*
     * Only the sensible part is linearized; the latent part is kept explicit
     * (its true slope changes sign at T_SAT).
     */
    dS[eqn] = cp_terms;
    C_UDMI(cell, cell_th, udm_edot_liq) = edot_fluid;

#undef LAT_HT_C
#undef CP_l_C
#undef CP_g_C

    return edot_fluid;
}

/*----------------------------------------------------------------------------------------------+
| Settings for UDS transport equation (diffusion equation)                                    |
| Smear of the evaporation / condensation mass source at interface cells (2 channels)         |
+----------------------------------------------------------------------------------------------*/
DEFINE_DIFFUSIVITY(smear_diff, cell, thread, liqORgas)
{
    /*
     * P1: scale the smear diffusion with the LOCAL cell size (udm_dxf cache) so
     * the smeared range follows the local mesh (Hardt-Wondra).  thread is the
     * mixture-level thread of the smear UDS, the same thread the udm_dxf cache
     * was written on in global_cell_scale.  On the uniform reference mesh
     * dxf_cell == dxf_min_global everywhere -> constant baseline.
     */
    real delta = 2.0e-5;
    Thread *mix = THREAD_SUPER_THREAD(thread);
    real dxf_cell = C_UDMI(cell, mix ? mix : thread, udm_dxf);

    if (dxf_cell <= 0.0)
        dxf_cell = dxf_min_global; /* before the first fill */

    return delta * dxf_cell;
}

DEFINE_SOURCE(smear_src_evap, cell, cell_th, dS, eqn)
{
    real sharp_evap = 0.0;
    real phi_evap = 0.0;

    /* Positive part of the signed sharp interface source. */
    sharp_evap = C_UDMI(cell, cell_th, udm_mdot_int);
    if (sharp_evap < 0.0)
        sharp_evap = 0.0;
    phi_evap = clamp_nonneg(C_UDSI(cell, cell_th, uds_smear_evap), UDS_FIELD_MAX);
    dS[eqn] = -1.0;
    return sharp_evap - phi_evap;
}

DEFINE_SOURCE(smear_src_cond, cell, cell_th, dS, eqn)
{
    real sharp_cond = 0.0;
    real phi_cond = 0.0;

    /* Magnitude of the negative part of the signed sharp interface source. */
    sharp_cond = C_UDMI(cell, cell_th, udm_mdot_int);
    if (sharp_cond > 0.0)
        sharp_cond = 0.0;
    sharp_cond = -1.0 * sharp_cond;
    phi_cond = clamp_nonneg(C_UDSI(cell, cell_th, uds_smear_cond), UDS_FIELD_MAX);
    dS[eqn] = -1.0;
    return sharp_cond - phi_cond;
}

/*------------------------------------+
| DEFINE_EXECUTE_AT_END              |
+------------------------------------*/
DEFINE_EXECUTE_AT_END(run_at_end)
{
    /*------------------------+
    | Write data files        |
    +------------------------*/
    if (I_AM_NODE_ZERO_P)
    {
        FILE *fp = NULL;
        char filename[] = "datafile.txt";

        real ct = CURRENT_TIME;
        /*
         * P1: worst-cell CFL estimate (mydeltat style).  cflvel_global is
         * max(|vel|/dxf_cell) from get_maxmin; on the uniform reference mesh it
         * equals umax/dxf_min_global, identical at the printed precision.
         */
        real cfl_now = cflvel_global * CURRENT_TIMESTEP;
        if ((fp = fopen(filename, "a")) == NULL)
        {
            Error("Unable to open %s for writing\n", filename);
        }
        /*
         * 12 columns: time | vofmin | umax | dt | cfl_max | n_int |
         *   mdot_int_all | mdot_int_evap_all | mdot_int_cond_all | mdot_own_all |
         *   mdot_v_all | mdot_l_all
         * Conservation checks (up to round-off):
         *   mdot_l_all ~ -mdot_v_all ALWAYS (fix B mirror rescale)
         *   mdot_v_all ~ +mdot_int_all only while the per-cell smear cap is
         *   idle (when the cap bites, mdot_v_all is the smaller capped total;
         *   see smear_f_* in Debug_message)
         *   mdot_int_all = mdot_int_evap_all - mdot_int_cond_all
         *   total APPLIED liquid->vapor transfer = mdot_v_all + mdot_own_all
         */
        fprintf(fp, "%.16e %.6f %.6f %.6e %.6e %d %.16e %.16e %.16e %.16e %.16e %.16e\n",
                ct, vofmin, umax, CURRENT_TIMESTEP, cfl_now,
                n_int, mdot_int_all, mdot_int_evap_all, mdot_int_cond_all,
                mdot_own_all, mdot_v_all, mdot_l_all);
        fclose(fp);
    }
}

/*----------------------------------------------------------------------------------------------+
| DEFINE_DELTAT                                                                               |
| Customize solution time step                                                                |
+----------------------------------------------------------------------------------------------*/
DEFINE_DELTAT(mydeltat, mix_domain)
{
    real dt_return = 0.0;

    /*
     * Hard branch cap for this step: the CSF-limited dt_max when any vapor is
     * present, the DT_MAX_GLOBAL (0.1 s) pure-liquid cap otherwise.  Seeds the
     * first step and clamps the controller output below.
     */
    real dt_cap = 0.0;

    /*
     * P1: true worst-cell CFL velocity (max |vel|/dxf_cell, from get_maxmin)
     * replaces the global umax/dxf_min pair, which combined values from
     * different cells.  Before the first ADJUST the fallback is 0 -> as
     * conservative as the baseline umax = 0.  The host copy is synced at the
     * end of DEFINE_ADJUST (node_to_host_real_1).
     */
    real cflmax = cflvel_global * CURRENT_TIMESTEP;
    real dxf_min_cube = dxf_min_global * dxf_min_global * dxf_min_global;

    /*
     * Hard CSF dt_max: mean-density capillary limit of the Brackbill CSF model,
     *   dt_csf = CSF_CTRL * sqrt(0.5*(RHO_g+RHO_l) * dx^3 / (2*pi*SEGMA)),
     * where rho_mean = 0.5*(rho_l + rho_v) is the interface inertia.  Tracks
     * the measured mesh: the cube is a product chain instead of pow() because
     * dxf_min_global is constant after the first ADJUST.  Global ceiling: dt is
     * never allowed above DT_MAX_GLOBAL.
     */
    dt_max = CSF_CTRL * sqrt(0.5 * (RHO_g + RHO_l) * dxf_min_cube /
                             (2 * M_PI * SEGMA));
    if (dt_max > DT_MAX_GLOBAL)
    {
        dt_max = DT_MAX_GLOBAL;
    }

    /* Branch cap for this step (same branch choice as the controller calls below). */
    dt_cap = (vofmin < 0.5) ? dt_max : DT_MAX_GLOBAL;

    /*
     * First-step dt seed (steady-field transient restart).  Without a
     * trustworthy dt the old code entered the CFL controller with the
     * times_init placeholder (0.1 s) or a zero Times struct (no Initialize),
     * and the decrease-branch rate floor MAX(coef_dec*d_t, ...) returned a dt
     * far above the CSF limit on the very first step, blowing the interface
     * apart.  The seed deliberately ignores vofmin: the first DEFINE_DELTAT of
     * a run precedes the first DEFINE_ADJUST, so vofmin may still be stale
     * (library default 1.0) even when the starting field is full of vapor -
     * only the hard CSF cap can be trusted.  Seeding one decade below it is
     * safe for any starting field; the CFL controller then raises dt again
     * (gated climb: x1.2 at most every 8 steps, about a hundred steps per
     * decade).
     *
     * Re-seed triggers: (a) dt never validated in this run (DEFINE_INIT cleared
     * the flag and no times_hdf5_load succeeded since), (b) dt non-positive
     * (zero Times struct / failed load), (c) dt above the live branch cap
     * (nucleation transition, over-limit restart data, remesh).
     */
    if (!dt_seeded || time.current_dt <= 0.0 || time.current_dt > dt_cap)
    {
        time.current_dt = DT_SEED_FRAC * dt_max;
        dt_seeded = 1;

        /*
         * A seed means the whole controller state is untrustworthy, not just
         * dt.  A zero Times struct (run started without Initialize) carries
         * coef_inc = 0: the increase branch then computes
         * dt_new = MIN(0*d_t, factor*d_t) = 0, never exceeds d_t, and dt stays
         * frozen at the seed value forever.  A loaded /mydata can instead carry
         * istep_inc far above the restarted N_TIME and gate increases off for
         * thousands of steps.  Reset the controller so the gated climb restarts
         * from the seed.
         */
        if (time.coef_inc <= 1.0)
        {
            time.coef_inc = 1.2;
        }
        if (time.coef_dec <= 0.0 || time.coef_dec >= 1.0)
        {
            time.coef_dec = 0.5;
        }
        time.nhist = 0;
        time.istep_inc = N_TIME;
        memset(time.cfl_hist, 0, sizeof(time.cfl_hist));
        Message0("@mydeltat; dt seed: dt = %g (controller state reset)\n",
                 time.current_dt);
    }

    /* Set Times structure */
    time.physical_time = CURRENT_TIME;
    time.current_step = N_TIME;
    time.cfl_max = cflmax;

    /*
     * Interface present (any vapor anywhere -> vofmin < 0.5): tight CFL and the
     * CSF-limited dt_max.  Pure liquid (own-source evaporation included):
     * looser CFL with the 0.1 s cap; the LEE_MAX_DALPHA cap bounds the own
     * source per step, and the moment a vapor cell appears vofmin falls and
     * this branch switches to CFL_WITH on its own.
     */
    if (vofmin < 0.5)
    {
        /* interface is included */
        times_control_dt(&time, cflmax, CFL_WITH, dt_max);
    }
    else
    {
        /* interface is not included */
        times_control_dt(&time, cflmax, CFL_WO, DT_MAX_GLOBAL);
    }

    /*
     * Final hard clamp: the controller must never keep dt above the branch cap
     * (with the fixed times_control_dt branches this is defense in depth, e.g.
     * for a loaded dt above the current cap).
     */
    if (time.current_dt > dt_cap)
    {
        time.current_dt = dt_cap;
        Message0("@mydeltat; dt clamped to cap: dt = %g\n", time.current_dt);
    }

    dt_return = time.current_dt;
    return dt_return;
}

DEFINE_RW_HDF_FILE(write_structs_data, filename)
{
    /*
     * v2.x writes no complete user dataset; if one is added later, call
     * Write_Complete_User_Dataset BEFORE any Write_User_Attributes in the same
     * macro (a Fluent ordering quirk).
     */
    char *path = "/mydata";
    times_hdf5_save(&time, filename, path);
}

DEFINE_RW_HDF_FILE(read_structs_data, filename)
{
    /* Pay attention to the order of the load sequence */
    char *path = "/mydata";

    /*
     * Sentinel: if the data file carries no /mydata dataset (e.g. a steady
     * field written without this UDF), Read_User_Attributes leaves the Times
     * struct untouched and the sentinel survives.  The first DEFINE_DELTAT then
     * re-seeds the time step instead of trusting the times_init 0.1 s
     * placeholder.
     */
    time.current_dt = -1.0;
    times_hdf5_load(&time, filename, path);

    /*
     * A successfully loaded dt is authoritative on a normal transient restart:
     * suppress the first-step seed.  A failed load leaves current_dt < 0 and
     * dt_seeded = 0, so mydeltat re-seeds.
     */
    dt_seeded = (time.current_dt >= 0.0) ? 1 : 0;
}
