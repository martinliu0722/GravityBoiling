/* ==================== [11/17] phasechange_macro_interface.c ==================== */
#include "phasechange.h"
#include "fluidprops.h" /* SatProps + fluidprops_sat() (fixed at 480 kPa) */

/*
 * Header: phasechange.h
 * Name: macro_interface
 * Function: GLOBAL Lee mass transfer + dual-channel Hardt & Wondra (2008)
 *           smearing of the interface source (evaporation / condensation split).
 *
 * Model (v2.3, GLOBAL Lee, dual-channel smear):
 * The mass source is the volumetric Lee relaxation law (units 1/s), evaluated
 * in EVERY fluid cell:
 *   evaporation (T >= T_SAT): S = +LEE_Re * alpha_l * RHO_l * (T-T_SAT) / T_SAT
 *   condensation (T < T_SAT): S = -LEE_Rc * alpha_g * RHO_g * (T_SAT-T) / T_SAT
 * Pure-liquid cells -> evaporation branch (alpha_l ~ 1, alpha_g ~ 0).
 * Pure-vapor cells -> condensation branch (alpha_g ~ 1, alpha_l ~ 0).
 * Interface cells -> the full sharp source (both phases present).
 *
 * Cell classification (VOF band):
 *   interface  = VOF_CUTOFF <= vofl <= 1 - VOF_CUTOFF
 *   pure liquid = vofl > 1 - VOF_CUTOFF
 *   pure vapor  = vofl < VOF_CUTOFF
 *
 * Applied source:
 * Pure cells keep their OWN Lee source S_own(c) (captured per step, capped by
 * the own-source limiter); they ALSO receive the smeared interface source by
 * Hardt.  Interface cells keep NOTHING locally (their source is moved out).
 *
 * Dual-channel smearing (subcooled support):
 * The pooled signed sharp source s(c) is split per interface cell into
 *   evaporation part  evap(c) = max(s, 0)   (>= 0)
 *   condensation part cond(c) = max(-s, 0)  (>= 0)
 * Each part is smeared through its OWN non-negative UDS field by the pure
 * diffusion equations driven by smear_src_evap / smear_src_cond (main.c):
 *   uds_smear_evap -> phi_evap >= 0
 *   uds_smear_cond -> phi_cond >= 0
 * Keeping both channels non-negative everywhere is the load-bearing detail:
 * the reservoir capacities below are then sums of non-negative terms, so
 * simultaneous evaporation and condensation can never cancel each other inside
 * a denominator (the failure mode of a single signed smear field).
 *
 * Redistribution (per channel, both reservoirs required):
 * reservoir capacities (kg/s, all >= 0):
 *   denom_evap_l = sum_pure_liq( vofl * phi_evap * V )
 *   denom_evap_v = sum_pure_vap( vofv * phi_evap * V )
 *   denom_cond_l = sum_pure_liq( vofl * phi_cond * V )
 *   denom_cond_v = sum_pure_vap( vofv * phi_cond * V )
 * Each channel is armed only when its own pool AND BOTH of its reservoirs are
 * above SMEAR_EPS; a one-sided channel would create mass out of nothing, so
 * the whole channel is voided instead (own sources still act and rebuild the
 * missing pure phase, so this is only a brief bootstrap window).
 * Armed channels renormalize so that, up to round-off:
 *   sum(evap vapor deposit * V)  = +mdot_int_evap_all
 *   sum(evap liquid deposit * V) = -mdot_int_evap_all
 *   sum(cond vapor deposit * V)  = -mdot_int_cond_all
 *   sum(cond liquid deposit * V) = +mdot_int_cond_all
 * hence
 *   sum(udm_mdot_int_v * V) = +mdot_int_all
 *   sum(udm_mdot_int_l * V) = -mdot_int_all
 * with mdot_int_all = mdot_int_evap_all - mdot_int_cond_all (signed).
 *
 * Sharp fallback (v2.2, fixes the voided-channel deadlock):
 * With the guard above, one missing pure phase voided a whole channel and the
 * interface source was silently removed (run5: alpha_v capped at 0.90 -> no
 * pure vapor cell -> evaporation channel off forever -> alpha_v froze).  A
 * channel that is NOT armed while its pool is nonzero now re-applies its sharp
 * source directly in the interface cells (classic sharp Lee, both phases
 * present, the deposits are exact local negatives), capped by OWN_CAP_C
 * exactly like the own sources (excess discarded).  The own sources keep
 * rebuilding the missing pure phase; once it exists the channel re-arms and
 * the fallback stops.
 *
 * Smear cap + mirror rescale (fix B): an armed deposit renorm*vof*phi is
 * capped per cell at the own-source limiter (OWN_CAP_C); both sides of the
 * channel are then rescaled to the smaller capped total, so
 * sum(mdot_int_v*V) = -sum(mdot_int_l*V) stays exact.
 *
 * Energy (fix A): the latent heat is charged to the DISAPPEARING-phase cell,
 * LAT_HT*(udm_mdot_evap_l - udm_mdot_cond_v - udm_mdot_own), so the latent sink
 * always matches what the continuity equations actually see, cell by cell.
 *
 * Called by: DEFINE_ADJUST(adjust) in main.c.  Transient: ONCE per time step
 * (if (first_iteration), frozen source); steady: 1st iteration.
 *
 * Optimization (2026-11-17, A-D): when BOTH channel pools are empty the two
 * redistribution passes are skipped (they could only write zeros); the deposit
 * fields are zeroed once on the transition (smear_dirty) so the SOURCE macros
 * never read stale values.  Reported integrals keep their initialized zeros.
 *
 * Working fluid (FLUID_R134A): 1 = R134a.  T_SAT, RHO_l, RHO_g and the
 * own-source cap (OWN_CAP_R134A = MIN of the per-step VOF limiter and the
 * dt-independent LEE_CAP_RATE ceiling) come from fluidprops_sat(): rated
 * 480 kPa constants.  0 = water: v2.3.
 */
/* Limit a nonnegative transfer by available donor inventory per second. */
static real donor_limit(real alpha, real rho, real dt, real used)
{
    if (!isfinite(dt) || dt<=0.0 || !isfinite(alpha) || !isfinite(used)) {
        Error("Invalid donor state in phase change.\n");
        return 0.0;
    }
    return MAX(0.0, MIN(1.0,MAX(0.0,alpha))*rho/dt - used);
}

void phasechange_macro_interface(GlobalPointers *gp,
                                 real *renorm_evap_nl, real *renorm_evap_nv,
                                 real *renorm_cond_nl, real *renorm_cond_nv,
                                 real *mdot_int_all, real *mdot_int_evap_all,
                                 real *mdot_int_cond_all, real *mdot_own_all,
                                 real *mdot_l_all, real *mdot_v_all,
                                 real *denom_evap_l, real *denom_evap_v,
                                 real *denom_cond_l, real *denom_cond_v,
                                 real *smear_f_evap, real *smear_f_cond,
                                 int *cond_active, int *n_int)
{
#if !RP_HOST
    cell_t cell;
    Domain *mix_domain = gp->mix_domain;
    Thread *cell_th = gp->cell_th;
    Thread *liq_th = NULL; /* reassigned to the loop zone's phase thread (multi-zone safe) */

    real vofl = 0.0;
    real vofv = 0.0;
    real cell_vol = 0.0;
    real delta_T = 0.0;
    real temp = 0.0;
    real mdot_int = 0.0;
    real mdot_own = 0.0;
    real phi_evap = 0.0;
    real phi_cond = 0.0;
    real evap_s = 0.0;
    real cond_s = 0.0;
    real mdot_int_l = 0.0;
    real mdot_int_v = 0.0;
    real m_evap_v = 0.0;
    real m_cond_v = 0.0;
    real m_evap_l = 0.0;
    real m_cond_l = 0.0;
    real n_int_scal = 0.0;
    real dt_now = 0.0;
    real pmin=1.e30, pmax=-1.e30, pabs_local;
    int nlow=0, nhigh=0, nnonpos=0, nbad=0;

#if !FLUID_R134A
    real own_cap = 0.0;
#else
    SatProps sp_loc;       /* saturation state from fluidprops_sat() (fixed) */
    real cap_loc = 0.0;    /* per-cell own-source cap (same form as water) */
#endif

    /*
     * [fix B] per-channel capped deposit totals (kg/s) and mirror-rescale
     * factors; armed pure-cell deposits only (fallback deposits are exact local
     * negatives in their interface cell and are never rescaled).
     */
    real a_evap_v = 0.0; /* sum pure-vap min( m_evap_v, own_cap)*V (>= 0) */
    real a_evap_l = 0.0; /* sum pure-liq min(-m_evap_l, own_cap)*V (>= 0) */
    real a_cond_v = 0.0; /* sum pure-vap min(-m_cond_v, own_cap)*V (>= 0) */
    real a_cond_l = 0.0; /* sum pure-liq min( m_cond_l, own_cap)*V (>= 0) */
    real m_evap_appl = 0.0; /* evaporation actually applied after the cap (kg/s) */
    real m_cond_appl = 0.0; /* condensation actually applied after the cap (kg/s) */
    real f_evap_v = 1.0;    /* mirror-rescale factors (<= 1; 1 = cap idle) */
    real f_evap_l = 1.0;
    real f_cond_v = 1.0;
    real f_cond_l = 1.0;
    cxboolean armed_evap = FALSE;
    cxboolean armed_cond = FALSE;
    cxboolean fb_evap = FALSE; /* evaporation channel voided -> sharp fallback */
    cxboolean fb_cond = FALSE; /* condensation channel voided -> sharp fallback */

    /* Initialize the reported integrals and normalization factors. */
    *mdot_int_all = 0.0;
    *mdot_int_evap_all = 0.0;
    *mdot_int_cond_all = 0.0;
    *mdot_own_all = 0.0;
    *mdot_l_all = 0.0;
    *mdot_v_all = 0.0;
    *renorm_evap_nl = 0.0;
    *renorm_evap_nv = 0.0;
    *renorm_cond_nl = 0.0;
    *renorm_cond_nv = 0.0;
    *denom_evap_l = 0.0;
    *denom_evap_v = 0.0;
    *denom_cond_l = 0.0;
    *denom_cond_v = 0.0;
    *smear_f_evap = 1.0;
    *smear_f_cond = 1.0;
    *cond_active = 0;
    *n_int = 0;

    /*
     * Per-step cap on the vapor-VOF change produced by an own source in a pure
     * cell (unchanged from v2.0): |S_own| * dt / RHO_g <= LEE_MAX_DALPHA, i.e.
     * |S_own| <= LEE_MAX_DALPHA*RHO_g/dt (1.0 disables).  R134a: OWN_CAP_R134A
     * takes the MIN of this and the dt-independent ceiling LEE_CAP_RATE*rho_v.
     */
    dt_now = CURRENT_TIMESTEP;

#if !FLUID_R134A
    if (dt_now > 0.0)
    {
        own_cap = LEE_MAX_DALPHA * RHO_g / dt_now;
    }
    else
    {
        own_cap = 1.0e30; /* no valid dt yet: do not limit */
    }
#endif

    /* One fixed property update per real fluid cell per step; reuse in the energy source. */
#if FLUID_R134A
#define T_SAT_C C_UDMI(cell, cell_th, udm_tsat)
#define RHO_l_C R134A_CONST_RHO_L
#define RHO_g_C R134A_CONST_RHO_V
#define OWN_CAP_C (cap_loc)
#else
#define T_SAT_C T_SAT
#define RHO_l_C RHO_l
#define RHO_g_C RHO_g
#define OWN_CAP_C own_cap
#endif

    /* -------------------------------------------------------------------------
       Pass 1: global Lee source.
         interface cells -> udm_mdot_int (signed sharp source; its positive and
                           negative parts are pooled separately for the two
                           smear channels)
         pure cells      -> udm_mdot_own (own source, capped) + the four
                           (channel x phase) reservoir capacities
       ------------------------------------------------------------------------- */
    thread_loop_c(cell_th, mix_domain)
    {
        if (FLUID_THREAD_P(cell_th))
        {
            liq_th = THREAD_SUB_THREAD(cell_th, liq_phase_index); /* per-zone phase thread */
        }

        /*
         * Interior-only loop: a plain begin_c_loop also visits the partition
         * primary (exterior) mirror layer, so the PRF_GRSUM1 reductions below
         * would double-count every cell on a partition boundary (n_int and the
         * mdot_*_all pool columns read ~15-21% high on the 6-way test-3 run;
         * G4 field audit, 2026-11-19).  Per-cell values and the renorm ratios
         * are unchanged - only the globally reduced diagnostics were biased.
         */
        begin_c_loop_int(cell, cell_th)
        {
            if (FLUID_THREAD_P(cell_th))
            {
                vofl = C_VOF(cell, liq_th);
                vofv = 1.0 - vofl;
                cell_vol = C_VOLUME(cell, cell_th);
                phi_evap = clamp_nonneg(C_UDSI(cell, cell_th, uds_smear_evap), UDS_FIELD_MAX);
                phi_cond = clamp_nonneg(C_UDSI(cell, cell_th, uds_smear_cond), UDS_FIELD_MAX);
                temp = C_T(cell, cell_th);

#if FLUID_R134A
                pabs_local=ABS_P(C_P(cell, cell_th), op_press);
                if (!isfinite(pabs_local) || !isfinite(temp) || !isfinite(vofl)) {
                    ++nbad;
                    continue;
                }
                pmin=MIN(pmin,pabs_local);
                pmax=MAX(pmax,pabs_local);
                nlow += (pabs_local<R134A_TABLE_MIN);
                nhigh += (pabs_local>R134A_TABLE_MAX);
                nnonpos += (pabs_local<=0.0);
                fluidprops_sat(pabs_local, &sp_loc);
                C_UDMI(cell,cell_th,udm_tsat)=sp_loc.T_sat;
                C_UDMI(cell,cell_th,udm_hfg)=sp_loc.h_fg;
                C_UDMI(cell,cell_th,udm_p_sat)=sp_loc.p_sat;
                cap_loc = OWN_CAP_R134A(RHO_g_C, dt_now);
#endif
                delta_T = temp - T_SAT_C;

                mdot_int = 0.0;
                mdot_own = 0.0;
                if (vofl >= VOF_CUTOFF && vofl <= 1.0 - VOF_CUTOFF)
                {
                    /* Interface cell: full sharp Lee source (pooled, not applied). */
                    if (delta_T >= 0.0)
                    {
                        mdot_int = LEE_Re * vofl * RHO_l_C * delta_T / T_SAT_C;
                    }
                    else
                    {
                        mdot_int = LEE_Rc * vofv * RHO_g_C * delta_T / T_SAT_C; /* negative */
                    }
                    if (mdot_int>0.0)
                        mdot_int=MIN(mdot_int,donor_limit(vofl,RHO_l_C,dt_now,0.0));
                    else if (mdot_int<0.0)
                        mdot_int=-MIN(-mdot_int,donor_limit(vofv,RHO_g_C,dt_now,0.0));
                    evap_s = (mdot_int > 0.0) ? mdot_int : 0.0;
                    cond_s = (mdot_int < 0.0) ? -mdot_int : 0.0;
                    (*mdot_int_all) += mdot_int * cell_vol;      /* signed */
                    (*mdot_int_evap_all) += evap_s * cell_vol;   /* >= 0 */
                    (*mdot_int_cond_all) += cond_s * cell_vol;   /* >= 0 */
                    n_int_scal += 1.0;
                }
                else if (vofl > 1.0 - VOF_CUTOFF)
                {
                    /* Pure liquid: evaporation branch, own source (capped). */
                    if (delta_T > 0.0)
                    {
                        mdot_own = LEE_Re * vofl * RHO_l_C * delta_T / T_SAT_C;
                        real limit=MIN(OWN_CAP_C,donor_limit(vofl,RHO_l_C,dt_now,0.0));
                        mdot_own=MIN(limit,MAX(0.0,mdot_own));
                    }
                    (*mdot_own_all) += mdot_own * cell_vol;
                    (*denom_evap_l) += vofl * phi_evap * cell_vol;
                    (*denom_cond_l) += vofl * phi_cond * cell_vol;
                }
                else
                {
                    /* Pure vapor: condensation branch, own source (capped). */
                    if (delta_T < 0.0)
                    {
                        mdot_own = LEE_Rc * vofv * RHO_g_C * delta_T / T_SAT_C; /* negative */
                        real limit=MIN(OWN_CAP_C,donor_limit(vofv,RHO_g_C,dt_now,0.0));
                        mdot_own=-MIN(limit,MAX(0.0,-mdot_own));
                    }
                    (*mdot_own_all) += mdot_own * cell_vol;
                    (*denom_evap_v) += vofv * phi_evap * cell_vol;
                    (*denom_cond_v) += vofv * phi_cond * cell_vol;
                }
                C_UDMI(cell, cell_th, udm_mdot_int) = mdot_int; /* signed */
                C_UDMI(cell, cell_th, udm_mdot_own) = mdot_own;
            } /* end of fluid cells */
        }
        end_c_loop_int(cell, cell_th)
    } /* end of thread_loop_c */

#if RP_NODE
    pmin=PRF_GRLOW1(pmin);
    pmax=PRF_GRHIGH1(pmax);
    nlow=PRF_GISUM1(nlow);
    nhigh=PRF_GISUM1(nhigh);
    nnonpos=PRF_GISUM1(nnonpos);
    nbad=PRF_GISUM1(nbad);
#endif
#if FLUID_R134A
    Message0("@sat step=%d pmin=%g pmax=%g low=%d high=%d nonpos=%d invalid=%d\n",
             N_TIME,pmin,pmax,nlow,nhigh,nnonpos,nbad);
    if (nbad) {
        Error("Non-finite input to phase change.\n");
        return;
    }
#endif
#if RP_NODE
    *mdot_int_all = PRF_GRSUM1(*mdot_int_all);
    *mdot_int_evap_all = PRF_GRSUM1(*mdot_int_evap_all);
    *mdot_int_cond_all = PRF_GRSUM1(*mdot_int_cond_all);
    *mdot_own_all = PRF_GRSUM1(*mdot_own_all);
    *denom_evap_l = PRF_GRSUM1(*denom_evap_l);
    *denom_evap_v = PRF_GRSUM1(*denom_evap_v);
    *denom_cond_l = PRF_GRSUM1(*denom_cond_l);
    *denom_cond_v = PRF_GRSUM1(*denom_cond_v);
    n_int_scal = PRF_GRSUM1(n_int_scal);
#endif
    *n_int = (int)(n_int_scal + 0.5);

    /* Diagnostic switch: any condensation pool at all -> dual-channel regime. */
    *cond_active = ((*mdot_int_cond_all) > COND_SWITCH_EPS) ? 1 : 0;

    /* -------------------------------------------------------------------------
       Per-channel double-reservoir guard.
       A channel is armed only when its pool AND BOTH phase reservoirs (vapor
       and liquid) are above SMEAR_EPS; otherwise the whole channel is voided
       (its renorms stay 0).  One-sided arming would deposit mass into a single
       phase and break conservation, so it is never allowed.
       ------------------------------------------------------------------------- */
    armed_evap = ((*mdot_int_evap_all) > SMEAR_EPS &&
                  (*denom_evap_l) > SMEAR_EPS && (*denom_evap_v) > SMEAR_EPS);
    armed_cond = ((*mdot_int_cond_all) > SMEAR_EPS &&
                  (*denom_cond_l) > SMEAR_EPS && (*denom_cond_v) > SMEAR_EPS);

    if (armed_evap)
    {
        *renorm_evap_nl = (*mdot_int_evap_all) / (*denom_evap_l);
        *renorm_evap_nv = (*mdot_int_evap_all) / (*denom_evap_v);
    }
    if (armed_cond)
    {
        *renorm_cond_nl = (*mdot_int_cond_all) / (*denom_cond_l);
        *renorm_cond_nv = (*mdot_int_cond_all) / (*denom_cond_v);
    }

    /* -------------------------------------------------------------------------
       Per-channel sharp fallback.
       A channel that is NOT armed while its own pool is nonzero used to let
       the pooled interface source fall on the floor (all four renorms 0 ->
       the run5 deadlock: alpha_v capped at 0.90, so no cell ever classified as
       pure vapor, the evaporation channel stayed voided forever and the
       interface source never acted).  Instead, the voided channel re-applies
       its sharp source DIRECTLY in the interface cells (classic sharp Lee,
       both phases present there, sources are exact local negatives), capped
       by the same LEE_MAX_DALPHA limiter as the own sources (excess above the
       cap is discarded).  The own sources keep rebuilding the missing pure
       phase, so the channel re-arms and the fallback silently stops.
       ------------------------------------------------------------------------- */
    fb_evap = (!armed_evap) && ((*mdot_int_evap_all) > SMEAR_EPS);
    fb_cond = (!armed_cond) && ((*mdot_int_cond_all) > SMEAR_EPS);

    /* -------------------------------------------------------------------------
       [B] Empty-pool shortcut.
       Both pools can be exactly zero while interface cells still exist (all
       at T == T_SAT) or after the last vapor has condensed.  Then Pass 2/3
       have nothing to distribute: every deposit is a product of a pool-derived
       renorm, so those passes would rewrite zeros and their reductions would
       return zeros.  Skipping them saves two full domain sweeps per step.
       The one thing Pass 2/3 leave behind is the deposit fields
       (udm_mdot_int_v/l and UDMs 6..9), which the SOURCE macros read every
       iteration, so they must be cleared ONCE when the pools fall to zero: a
       loaded data file or the last nonzero step can still hold nonzero
       deposits.  smear_dirty tracks that (1 = may hold stale values).
       The pools are PRF_GRSUM1-reduced, hence bit-identical on every node, so
       all nodes take this branch together and no collective call is skipped
       inconsistently.  The reported integrals and renorms keep their
       initialized values (mdot_v_all = mdot_l_all = 0, renorm_* = 0,
       smear_f_* = 1), exactly what Pass 2/3 would produce here.
       ------------------------------------------------------------------------- */
    if ((*mdot_int_evap_all) <= SMEAR_EPS && (*mdot_int_cond_all) <= SMEAR_EPS)
    {
        if (smear_dirty)
        {
            thread_loop_c(cell_th, mix_domain)
            {
                begin_c_loop_int(cell, cell_th)
                {
                    if (FLUID_THREAD_P(cell_th))
                    {
                        C_UDMI(cell, cell_th, udm_mdot_int_l) = 0.0;
                        C_UDMI(cell, cell_th, udm_mdot_int_v) = 0.0;
                        C_UDMI(cell, cell_th, udm_mdot_evap_v) = 0.0;
                        C_UDMI(cell, cell_th, udm_mdot_cond_v) = 0.0;
                        C_UDMI(cell, cell_th, udm_mdot_evap_l) = 0.0;
                        C_UDMI(cell, cell_th, udm_mdot_cond_l) = 0.0;
                    }
                }
                end_c_loop_int(cell, cell_th)
            }
            smear_dirty = 0;
        }
        return;
    }

    /* A nonzero pool means Pass 2/3 will overwrite every deposit cell below. */
    smear_dirty = 1;

    /* -------------------------------------------------------------------------
       Pass 2: redistribute each channel into the pure phases (signed sum).
         pure vapor:  mdot_int_v = +renorm_evap_nv*vofv*phi_evap
                                   -renorm_cond_nv*vofv*phi_cond
         pure liquid: mdot_int_l = -renorm_evap_nl*vofl*phi_evap
                                   +renorm_cond_nl*vofl*phi_cond
       Interface cells get 0 when both channels are armed or empty; a channel
       in fallback mode re-applies its own sharp source there instead.
       The four per-channel deposits are kept in UDMs 6..9 for diagnostics.
       ------------------------------------------------------------------------- */
    thread_loop_c(cell_th, mix_domain)
    {
        if (FLUID_THREAD_P(cell_th))
        {
            liq_th = THREAD_SUB_THREAD(cell_th, liq_phase_index); /* per-zone phase thread */
        }
        begin_c_loop_int(cell, cell_th)
        {
            if (FLUID_THREAD_P(cell_th))
            {
                vofl = C_VOF(cell, liq_th);
                vofv = 1.0 - vofl;
                cell_vol = C_VOLUME(cell, cell_th);
                phi_evap = clamp_nonneg(C_UDSI(cell, cell_th, uds_smear_evap), UDS_FIELD_MAX);
                phi_cond = clamp_nonneg(C_UDSI(cell, cell_th, uds_smear_cond), UDS_FIELD_MAX);

#if FLUID_R134A
                cap_loc = OWN_CAP_R134A(RHO_g_C, dt_now);
#endif

                m_evap_v = 0.0;
                m_cond_v = 0.0;
                m_evap_l = 0.0;
                m_cond_l = 0.0;

                if (vofl < VOF_CUTOFF)
                {
                    /* Pure vapor */
                    m_evap_v = (*renorm_evap_nv) * vofv * phi_evap;        /* >= 0 */
                    m_cond_v = -1.0 * (*renorm_cond_nv) * vofv * phi_cond; /* <= 0 */

                    /*
                     * [fix B] per-cell smear cap - the same limiter as the own
                     * sources: a smeared deposit may not move more than
                     * LEE_MAX_DALPHA of vapor VOF in one step, however large
                     * the channel renorm is (a tiny pure-phase reservoir
                     * concentrates the whole pool into a few cells).  The
                     * mirror rescale after this loop restores the global
                     * vapor/liquid balance; the excess is discarded, exactly
                     * like the sharp fallback below.
                     */
                    if (m_evap_v > OWN_CAP_C)
                        m_evap_v = OWN_CAP_C;
                    if (-m_cond_v > OWN_CAP_C)
                        m_cond_v = -OWN_CAP_C;
                    a_evap_v += m_evap_v * cell_vol;
                    /* Reserve the mass already consumed by local condensation. */
                    m_cond_v=-MIN(-m_cond_v,donor_limit(vofv,RHO_g_C,dt_now,
                                         -C_UDMI(cell,cell_th,udm_mdot_own)));
                    a_cond_v += (-m_cond_v) * cell_vol;
                }
                else if (vofl > 1.0 - VOF_CUTOFF)
                {
                    /* Pure liquid */
                    m_evap_l = -1.0 * (*renorm_evap_nl) * vofl * phi_evap; /* <= 0 */
                    m_cond_l = (*renorm_cond_nl) * vofl * phi_cond;        /* >= 0 */
                    if (-m_evap_l > OWN_CAP_C)
                        m_evap_l = -OWN_CAP_C;
                    if (m_cond_l > OWN_CAP_C)
                        m_cond_l = OWN_CAP_C;
                    m_evap_l=-MIN(-m_evap_l,donor_limit(vofl,RHO_l_C,dt_now,
                                         C_UDMI(cell,cell_th,udm_mdot_own)));
                    a_evap_l += (-m_evap_l) * cell_vol;
                    a_cond_l += m_cond_l * cell_vol;
                }
                else if (fb_evap || fb_cond)
                {
                    /*
                     * Interface cell, fallback mode: re-apply the sharp source
                     * of the voided channel(s) here (classic sharp Lee).  The
                     * cell holds both phases, so the vapor/liquid deposits are
                     * exact local negatives - no reservoir guard needed.  Capped
                     * by the own-source limiter; the excess is discarded.
                     */
                    mdot_int = C_UDMI(cell, cell_th, udm_mdot_int); /* signed sharp source */
                    evap_s = (mdot_int > 0.0) ? mdot_int : 0.0;
                    cond_s = (mdot_int < 0.0) ? -mdot_int : 0.0;
                    if (fb_evap && evap_s > 0.0)
                    {
                        if (evap_s > OWN_CAP_C)
                            evap_s = OWN_CAP_C;
                        m_evap_v = evap_s;        /* >= 0: vapor gains */
                        m_evap_l = -1.0 * evap_s; /* <= 0: liquid loses */
                    }
                    if (fb_cond && cond_s > 0.0)
                    {
                        if (cond_s > OWN_CAP_C)
                            cond_s = OWN_CAP_C;
                        m_cond_v = -1.0 * cond_s; /* <= 0: vapor loses */
                        m_cond_l = cond_s;        /* >= 0: liquid gains */
                    }
                }

                /*
                 * [fix B] Pass 2 stores only the four capped per-channel
                 * deposits; the signed sums (udm_mdot_int_v/l) and the
                 * mdot_v_all/mdot_l_all integrals move to Pass 3, after the
                 * mirror rescale.  Fallback interface cells are final here
                 * (their deposits are exact local negatives).
                 */
                C_UDMI(cell, cell_th, udm_mdot_evap_v) = m_evap_v;
                C_UDMI(cell, cell_th, udm_mdot_cond_v) = m_cond_v;
                C_UDMI(cell, cell_th, udm_mdot_evap_l) = m_evap_l;
                C_UDMI(cell, cell_th, udm_mdot_cond_l) = m_cond_l;
            } /* end of fluid cells */
        }
        end_c_loop_int(cell, cell_th)
    } /* end of thread_loop_c */

#if RP_NODE
    a_evap_v = PRF_GRSUM1(a_evap_v);
    a_evap_l = PRF_GRSUM1(a_evap_l);
    a_cond_v = PRF_GRSUM1(a_cond_v);
    a_cond_l = PRF_GRSUM1(a_cond_l);
#endif

    /* -------------------------------------------------------------------------
       [fix B] Mirror rescale.  The per-cell cap can cut one side of a channel
       harder than the other; a one-sided deposit would create mass out of
       nothing (the arming guard above never allows it, and neither does this).
       Both sides of a channel are scaled down to the smaller capped total:
           M = min(A_vapor_side, A_liquid_side),  f_side = M / A_side  (<= 1)
       so that sum(mdot_int_v*V) = +M_evap - M_cond = -sum(mdot_int_l*V)
       EXACTLY, while every deposit stays <= own_cap.  When no deposit is capped,
       A_v = A_l = the channel pool and every f is 1: bit-identical to the
       uncapped redistribution (regression anchor).
       ------------------------------------------------------------------------- */
    m_evap_appl = (a_evap_v < a_evap_l) ? a_evap_v : a_evap_l;
    m_cond_appl = (a_cond_v < a_cond_l) ? a_cond_v : a_cond_l;
    f_evap_v = (a_evap_v > SMEAR_EPS) ? m_evap_appl / a_evap_v : 1.0;
    f_evap_l = (a_evap_l > SMEAR_EPS) ? m_evap_appl / a_evap_l : 1.0;
    f_cond_v = (a_cond_v > SMEAR_EPS) ? m_cond_appl / a_cond_v : 1.0;
    f_cond_l = (a_cond_l > SMEAR_EPS) ? m_cond_appl / a_cond_l : 1.0;

    /*
     * Diagnostics: fraction of each ARMED pool that survived the cap (a
     * fallback channel applies its sharp source in-cell instead, so report 1
     * there).
     */
    *smear_f_evap = (armed_evap && (*mdot_int_evap_all) > SMEAR_EPS)
                        ? m_evap_appl / (*mdot_int_evap_all)
                        : 1.0;
    *smear_f_cond = (armed_cond && (*mdot_int_cond_all) > SMEAR_EPS)
                        ? m_cond_appl / (*mdot_int_cond_all)
                        : 1.0;

    /* -------------------------------------------------------------------------
       Pass 3 [fix B]: apply the mirror rescale to the armed pure-cell deposits,
       then assemble the signed per-cell sources and the reported integrals.
       Interface cells pass through untouched (armed: zero deposits; fallback:
       already final, mirrored in-cell).
       ------------------------------------------------------------------------- */
    thread_loop_c(cell_th, mix_domain)
    {
        if (FLUID_THREAD_P(cell_th))
        {
            liq_th = THREAD_SUB_THREAD(cell_th, liq_phase_index);
        }
        begin_c_loop_int(cell, cell_th)
        {
            if (FLUID_THREAD_P(cell_th))
            {
                vofl = C_VOF(cell, liq_th);
                cell_vol = C_VOLUME(cell, cell_th);
                m_evap_v = C_UDMI(cell, cell_th, udm_mdot_evap_v);
                m_cond_v = C_UDMI(cell, cell_th, udm_mdot_cond_v);
                m_evap_l = C_UDMI(cell, cell_th, udm_mdot_evap_l);
                m_cond_l = C_UDMI(cell, cell_th, udm_mdot_cond_l);
                if (vofl < VOF_CUTOFF)
                {
                    m_evap_v *= f_evap_v;
                    m_cond_v *= f_cond_v;
                }
                else if (vofl > 1.0 - VOF_CUTOFF)
                {
                    m_evap_l *= f_evap_l;
                    m_cond_l *= f_cond_l;
                }
                mdot_int_v = m_evap_v + m_cond_v;
                mdot_int_l = m_evap_l + m_cond_l;
                C_UDMI(cell, cell_th, udm_mdot_int_v) = mdot_int_v;
                C_UDMI(cell, cell_th, udm_mdot_int_l) = mdot_int_l;
                C_UDMI(cell, cell_th, udm_mdot_evap_v) = m_evap_v;
                C_UDMI(cell, cell_th, udm_mdot_cond_v) = m_cond_v;
                C_UDMI(cell, cell_th, udm_mdot_evap_l) = m_evap_l;
                C_UDMI(cell, cell_th, udm_mdot_cond_l) = m_cond_l;
                (*mdot_v_all) += mdot_int_v * cell_vol;
                (*mdot_l_all) += mdot_int_l * cell_vol;
            } /* end of fluid cells */
        }
        end_c_loop_int(cell, cell_th)
    } /* end of thread_loop_c */

#if RP_NODE
    *mdot_v_all = PRF_GRSUM1(*mdot_v_all);
    *mdot_l_all = PRF_GRSUM1(*mdot_l_all);
#endif

#undef T_SAT_C
#undef RHO_l_C
#undef RHO_g_C
#undef OWN_CAP_C

#endif /* !RP_HOST */
}
