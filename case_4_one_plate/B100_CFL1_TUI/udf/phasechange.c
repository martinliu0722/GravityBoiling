#include "myglobal.h"
#include "r134a_props_config.h"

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
    Thread *liq_th = NULL;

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

    SatProps sp_loc;
    real cap_loc = 0.0;

    real a_evap_v = 0.0;
    real a_evap_l = 0.0;
    real a_cond_v = 0.0;
    real a_cond_l = 0.0;
    real m_evap_appl = 0.0;
    real m_cond_appl = 0.0;
    real f_evap_v = 1.0;
    real f_evap_l = 1.0;
    real f_cond_v = 1.0;
    real f_cond_l = 1.0;
    cxboolean armed_evap = FALSE;
    cxboolean armed_cond = FALSE;
    cxboolean fb_evap = FALSE;
    cxboolean fb_cond = FALSE;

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

    dt_now = CURRENT_TIMESTEP;
    cap_loc = OWN_CAP_R134A(R134A_CONST_RHO_V, dt_now);

    /* Accumulate signed Lee transfer and receiving volumes on owned cells. */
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
                vofv = 1.0 - vofl;
                cell_vol = C_VOLUME(cell, cell_th);
                phi_evap = clamp_nonneg(C_UDSI(cell, cell_th, uds_smear_evap), UDS_FIELD_MAX);
                phi_cond = clamp_nonneg(C_UDSI(cell, cell_th, uds_smear_cond), UDS_FIELD_MAX);
                temp = C_T(cell, cell_th);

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

                delta_T = temp - sp_loc.T_sat;

                mdot_int = 0.0;
                mdot_own = 0.0;
                if (vofl >= VOF_CUTOFF && vofl <= 1.0 - VOF_CUTOFF)
                {
                    if (delta_T >= 0.0)
                    {
                        mdot_int = LEE_Re * vofl * R134A_CONST_RHO_L * delta_T / sp_loc.T_sat;
                    }
                    else
                    {
                        mdot_int = LEE_Rc * vofv * R134A_CONST_RHO_V * delta_T / sp_loc.T_sat;
                    }
                    if (mdot_int>0.0)
                        mdot_int=MIN(mdot_int,donor_limit(vofl,R134A_CONST_RHO_L,dt_now,0.0));
                    else if (mdot_int<0.0)
                        mdot_int=-MIN(-mdot_int,donor_limit(vofv,R134A_CONST_RHO_V,dt_now,0.0));
                    evap_s = (mdot_int > 0.0) ? mdot_int : 0.0;
                    cond_s = (mdot_int < 0.0) ? -mdot_int : 0.0;
                    (*mdot_int_all) += mdot_int * cell_vol;
                    (*mdot_int_evap_all) += evap_s * cell_vol;
                    (*mdot_int_cond_all) += cond_s * cell_vol;
                    n_int_scal += 1.0;
                }
                else if (vofl > 1.0 - VOF_CUTOFF)
                {
                    if (delta_T > 0.0)
                    {
                        mdot_own = LEE_Re * vofl * R134A_CONST_RHO_L * delta_T / sp_loc.T_sat;
                        real limit=MIN(cap_loc,donor_limit(vofl,R134A_CONST_RHO_L,dt_now,0.0));
                        mdot_own=MIN(limit,MAX(0.0,mdot_own));
                    }
                    (*mdot_own_all) += mdot_own * cell_vol;
                    (*denom_evap_l) += vofl * phi_evap * cell_vol;
                    (*denom_cond_l) += vofl * phi_cond * cell_vol;
                }
                else
                {
                    if (delta_T < 0.0)
                    {
                        mdot_own = LEE_Rc * vofv * R134A_CONST_RHO_V * delta_T / sp_loc.T_sat;
                        real limit=MIN(cap_loc,donor_limit(vofv,R134A_CONST_RHO_V,dt_now,0.0));
                        mdot_own=-MIN(limit,MAX(0.0,-mdot_own));
                    }
                    (*mdot_own_all) += mdot_own * cell_vol;
                    (*denom_evap_v) += vofv * phi_evap * cell_vol;
                    (*denom_cond_v) += vofv * phi_cond * cell_vol;
                }
                C_UDMI(cell, cell_th, udm_mdot_int) = mdot_int;
                C_UDMI(cell, cell_th, udm_mdot_own) = mdot_own;
            }
        }
        end_c_loop_int(cell, cell_th)
    }

#if RP_NODE
    pmin=PRF_GRLOW1(pmin);
    pmax=PRF_GRHIGH1(pmax);
    nlow=PRF_GISUM1(nlow);
    nhigh=PRF_GISUM1(nhigh);
    nnonpos=PRF_GISUM1(nnonpos);
    nbad=PRF_GISUM1(nbad);
#endif
    Message0("@sat step=%d pmin=%g pmax=%g low=%d high=%d nonpos=%d invalid=%d\n",
             N_TIME,pmin,pmax,nlow,nhigh,nnonpos,nbad);
    if (nbad) {
        Error("Non-finite input to phase change.\n");
        return;
    }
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

    *cond_active = ((*mdot_int_cond_all) > COND_SWITCH_EPS) ? 1 : 0;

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

    fb_evap = (!armed_evap) && ((*mdot_int_evap_all) > SMEAR_EPS);
    fb_cond = (!armed_cond) && ((*mdot_int_cond_all) > SMEAR_EPS);

    if ((*mdot_int_evap_all) <= SMEAR_EPS && (*mdot_int_cond_all) <= SMEAR_EPS)
    {
        /* Clear previous deposits once when both channels become inactive. */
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

    /* Apply local donor limits before balancing the two phases. */
    smear_dirty = 1;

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
                vofv = 1.0 - vofl;
                cell_vol = C_VOLUME(cell, cell_th);
                phi_evap = clamp_nonneg(C_UDSI(cell, cell_th, uds_smear_evap), UDS_FIELD_MAX);
                phi_cond = clamp_nonneg(C_UDSI(cell, cell_th, uds_smear_cond), UDS_FIELD_MAX);

                m_evap_v = 0.0;
                m_cond_v = 0.0;
                m_evap_l = 0.0;
                m_cond_l = 0.0;

                if (vofl < VOF_CUTOFF)
                {
                    m_evap_v = (*renorm_evap_nv) * vofv * phi_evap;
                    m_cond_v = -1.0 * (*renorm_cond_nv) * vofv * phi_cond;

                    if (m_evap_v > cap_loc)
                        m_evap_v = cap_loc;
                    if (-m_cond_v > cap_loc)
                        m_cond_v = -cap_loc;
                    a_evap_v += m_evap_v * cell_vol;

                    m_cond_v=-MIN(-m_cond_v,donor_limit(vofv,R134A_CONST_RHO_V,dt_now,
                                         -C_UDMI(cell,cell_th,udm_mdot_own)));
                    a_cond_v += (-m_cond_v) * cell_vol;
                }
                else if (vofl > 1.0 - VOF_CUTOFF)
                {
                    m_evap_l = -1.0 * (*renorm_evap_nl) * vofl * phi_evap;
                    m_cond_l = (*renorm_cond_nl) * vofl * phi_cond;
                    if (-m_evap_l > cap_loc)
                        m_evap_l = -cap_loc;
                    if (m_cond_l > cap_loc)
                        m_cond_l = cap_loc;
                    m_evap_l=-MIN(-m_evap_l,donor_limit(vofl,R134A_CONST_RHO_L,dt_now,
                                         C_UDMI(cell,cell_th,udm_mdot_own)));
                    a_evap_l += (-m_evap_l) * cell_vol;
                    a_cond_l += m_cond_l * cell_vol;
                }
                else if (fb_evap || fb_cond)
                {
                    mdot_int = C_UDMI(cell, cell_th, udm_mdot_int);
                    evap_s = (mdot_int > 0.0) ? mdot_int : 0.0;
                    cond_s = (mdot_int < 0.0) ? -mdot_int : 0.0;
                    if (fb_evap && evap_s > 0.0)
                    {
                        if (evap_s > cap_loc)
                            evap_s = cap_loc;
                        m_evap_v = evap_s;
                        m_evap_l = -1.0 * evap_s;
                    }
                    if (fb_cond && cond_s > 0.0)
                    {
                        if (cond_s > cap_loc)
                            cond_s = cap_loc;
                        m_cond_v = -1.0 * cond_s;
                        m_cond_l = cond_s;
                    }
                }

                C_UDMI(cell, cell_th, udm_mdot_evap_v) = m_evap_v;
                C_UDMI(cell, cell_th, udm_mdot_cond_v) = m_cond_v;
                C_UDMI(cell, cell_th, udm_mdot_evap_l) = m_evap_l;
                C_UDMI(cell, cell_th, udm_mdot_cond_l) = m_cond_l;
            }
        }
        end_c_loop_int(cell, cell_th)
    }

#if RP_NODE
    a_evap_v = PRF_GRSUM1(a_evap_v);
    a_evap_l = PRF_GRSUM1(a_evap_l);
    a_cond_v = PRF_GRSUM1(a_cond_v);
    a_cond_l = PRF_GRSUM1(a_cond_l);
#endif

    /* Match both sides to the smaller applied transfer to conserve mass. */
    m_evap_appl = (a_evap_v < a_evap_l) ? a_evap_v : a_evap_l;
    m_cond_appl = (a_cond_v < a_cond_l) ? a_cond_v : a_cond_l;
    f_evap_v = (a_evap_v > SMEAR_EPS) ? m_evap_appl / a_evap_v : 1.0;
    f_evap_l = (a_evap_l > SMEAR_EPS) ? m_evap_appl / a_evap_l : 1.0;
    f_cond_v = (a_cond_v > SMEAR_EPS) ? m_cond_appl / a_cond_v : 1.0;
    f_cond_l = (a_cond_l > SMEAR_EPS) ? m_cond_appl / a_cond_l : 1.0;

    *smear_f_evap = (armed_evap && (*mdot_int_evap_all) > SMEAR_EPS)
                        ? m_evap_appl / (*mdot_int_evap_all)
                        : 1.0;
    *smear_f_cond = (armed_cond && (*mdot_int_cond_all) > SMEAR_EPS)
                        ? m_cond_appl / (*mdot_int_cond_all)
                        : 1.0;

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
            }
        }
        end_c_loop_int(cell, cell_th)
    }

#if RP_NODE
    *mdot_v_all = PRF_GRSUM1(*mdot_v_all);
    *mdot_l_all = PRF_GRSUM1(*mdot_l_all);
#endif

#endif
}
