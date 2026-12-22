#include "myglobal.h"
#include "times.h"
#include "r134a_props_config.h"

real mdot_int_all = 0.0;
real mdot_int_evap_all = 0.0;
real mdot_int_cond_all = 0.0;
real mdot_own_all = 0.0;
real mdot_v_all = 0.0;
real mdot_l_all = 0.0;
real smear_f_evap = 1.0;
real smear_f_cond = 1.0;
real renorm_evap_nl = 0.0;
real renorm_evap_nv = 0.0;
real renorm_cond_nl = 0.0;
real renorm_cond_nv = 0.0;
real denom_evap_l = 0.0;
real denom_evap_v = 0.0;
real denom_cond_l = 0.0;
real denom_cond_v = 0.0;
int CONDENSATION_ACTIVE = 0;
int smear_dirty = 1;
real umax = 0.0;
real vofmin = 1.0;
real dt_max = 0.0;
int n_int = 0;

real dxf_min_global = dxf_min;
real dxf_max_global = dxf_max;
int dxf_ready = 0;
real cflvel_global = 0.0;

int dt_seeded = 0;
real op_press = 101325.0;

GlobalPointers gp;
Times time;

DEFINE_EXECUTE_ON_LOADING(udf_load, libname)
{
    Message0("@R134a: variable saturation = %d\n", R134A_VARIABLE_SAT);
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

/* Populate the cache after Fluent imports single-phase steady data. */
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

    Message0("@debug: t=%.6g dt=%.6g vofmin=%.6f umax=%.6f cflvel=%.6g\n",
             CURRENT_TIME, CURRENT_TIMESTEP, vofmin, umax, cflvel_global);
    Message0("@debug: op_press=%.6g Pa (cached in ADJUST)\n", op_press);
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

    Message0("@debug: smear_fallback: evap=%d cond=%d (pool>SMEAR_EPS and renorm==0 -> sharp source applied in-cell)\n",
             (mdot_int_evap_all > SMEAR_EPS && renorm_evap_nv == 0.0) ? 1 : 0,
             (mdot_int_cond_all > SMEAR_EPS && renorm_cond_nv == 0.0) ? 1 : 0);

    Message0("@debug: smear_cap: f_evap=%.6f f_cond=%.6f (applied/pool; 1 = cap idle or channel in fallback)\n",
             smear_f_evap, smear_f_cond);
    Message0("@debug: dxf_min_global=%.6e dxf_max_global=%.6e\n",
             dxf_min_global, dxf_max_global);
#endif
}

DEFINE_INIT(patch, domain)
{
    global_pointers_init(&gp);

    times_init(&time);

    n_int = 0;

    smear_dirty = 1;

    dxf_ready = 0;

    dt_seeded = 0;

    cell_t cell;
    Thread *mix_th;

    thread_loop_c(mix_th, domain)
    {
        if (!FLUID_THREAD_P(mix_th)) continue; /* Skip solid shells. */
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

DEFINE_ADJUST(adjust, mix_domain)
{
    global_pointers_init(&gp);

#if !RP_NODE
    op_press = (real)RP_Get_Real("operating-pressure");
#endif
    host_to_node_real_1(op_press);

    if (!dxf_ready)
    {
        global_cell_scale(&gp);
        node_to_host_real_1(dxf_min_global);
        node_to_host_real_1(dxf_max_global);
    }

    get_maxmin(&gp, &umax, &vofmin, &cflvel_global);

    /* Freeze mass transfer and saturation together for the entire time step. */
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

    node_to_host_real_1(vofmin);
    node_to_host_real_1(cflvel_global);
}

DEFINE_SOURCE(vap_src, cell, gas_th, dS, eqn)
{
    Thread *cell_th = THREAD_SUPER_THREAD(gas_th);

    real mdot_v = 0.0;
    real phi_evap = 0.0;
    real phi_cond = 0.0;

    phi_evap = clamp_nonneg(C_UDSI(cell, cell_th, uds_smear_evap), UDS_FIELD_MAX);
    phi_cond = clamp_nonneg(C_UDSI(cell, cell_th, uds_smear_cond), UDS_FIELD_MAX);

    mdot_v = C_UDMI(cell, cell_th, udm_mdot_int_v) + C_UDMI(cell, cell_th, udm_mdot_own);

    dS[eqn] = renorm_evap_nv * phi_evap - renorm_cond_nv * phi_cond;
    return mdot_v;
}

DEFINE_SOURCE(liq_src, cell, liq_th, dS, eqn)
{
    Thread *cell_th = THREAD_SUPER_THREAD(liq_th);

    real mdot_l = 0.0;
    real phi_evap = 0.0;
    real phi_cond = 0.0;

    phi_evap = clamp_nonneg(C_UDSI(cell, cell_th, uds_smear_evap), UDS_FIELD_MAX);
    phi_cond = clamp_nonneg(C_UDSI(cell, cell_th, uds_smear_cond), UDS_FIELD_MAX);

    mdot_l = C_UDMI(cell, cell_th, udm_mdot_int_l) - C_UDMI(cell, cell_th, udm_mdot_own);

    dS[eqn] = -1.0 * (renorm_evap_nl * phi_evap - renorm_cond_nl * phi_cond);
    return mdot_l;
}

DEFINE_SOURCE(liq_enrg_src, cell, cell_th, dS, eqn)
{
    real mdot_own = 0.0;
    real mdot_v_mac = 0.0;
    real mdot_l_mac = 0.0;
    real m_evap_l = 0.0;
    real m_cond_v = 0.0;
    real temp = 0.0;
    real latent = 0.0;
    real cp_terms = 0.0;
    real edot_fluid = 0.0;

#define LAT_HT_C C_UDMI(cell, cell_th, udm_hfg)
#define CP_l_C R134A_CONST_CP_L
#define CP_g_C R134A_CONST_CP_V

    mdot_own = C_UDMI(cell, cell_th, udm_mdot_own);
    mdot_v_mac = C_UDMI(cell, cell_th, udm_mdot_int_v);
    mdot_l_mac = C_UDMI(cell, cell_th, udm_mdot_int_l);
    m_evap_l = C_UDMI(cell, cell_th, udm_mdot_evap_l);
    m_cond_v = C_UDMI(cell, cell_th, udm_mdot_cond_v);
    temp = C_T(cell, cell_th);
    if (!isfinite(LAT_HT_C) || LAT_HT_C<=0.0) {
        Error("Energy source needs a valid frozen latent heat.\n");
        dS[eqn]=0.0;
        return 0.0;
    }

    latent = LAT_HT_C * (m_evap_l - m_cond_v - mdot_own);

    cp_terms = (mdot_v_mac + mdot_own) * CP_g_C +
               (mdot_l_mac - mdot_own) * CP_l_C;
    edot_fluid = latent + cp_terms * (temp - T_REF);

    dS[eqn] = cp_terms;
    C_UDMI(cell, cell_th, udm_edot_liq) = edot_fluid;

#undef LAT_HT_C
#undef CP_l_C
#undef CP_g_C

    return edot_fluid;
}

/* Phase threads share the mixture cell-size cache. */
DEFINE_DIFFUSIVITY(smear_diff, cell, thread, liqORgas)
{
    real delta = 2.0e-5;
    Thread *mix = THREAD_SUPER_THREAD(thread);
    real dxf_cell = C_UDMI(cell, mix ? mix : thread, udm_dxf);

    if (dxf_cell <= 0.0)
        dxf_cell = dxf_min_global;

    return delta * dxf_cell;
}

DEFINE_SOURCE(smear_src_evap, cell, cell_th, dS, eqn)
{
    real sharp_evap = 0.0;
    real phi_evap = 0.0;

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

    sharp_cond = C_UDMI(cell, cell_th, udm_mdot_int);
    if (sharp_cond > 0.0)
        sharp_cond = 0.0;
    sharp_cond = -1.0 * sharp_cond;
    phi_cond = clamp_nonneg(C_UDSI(cell, cell_th, uds_smear_cond), UDS_FIELD_MAX);
    dS[eqn] = -1.0;
    return sharp_cond - phi_cond;
}

/* datafile.txt: time, min liquid VOF, peak speed, dt, CFL, interface count,
 * interface net/evap/cond, pure-cell net, applied vapor/liquid transfer. */
DEFINE_EXECUTE_AT_END(run_at_end)
{
    if (I_AM_NODE_ZERO_P)
    {
        FILE *fp = NULL;
        char filename[] = "datafile.txt";

        real ct = CURRENT_TIME;

        real cfl_now = cflvel_global * CURRENT_TIMESTEP;
        if ((fp = fopen(filename, "a")) == NULL)
        {
            Error("Unable to open %s for writing\n", filename);
        }

        fprintf(fp, "%.16e %.6f %.6f %.6e %.6e %d %.16e %.16e %.16e %.16e %.16e %.16e\n",
                ct, vofmin, umax, CURRENT_TIMESTEP, cfl_now,
                n_int, mdot_int_all, mdot_int_evap_all, mdot_int_cond_all,
                mdot_own_all, mdot_v_all, mdot_l_all);
        fclose(fp);
    }
}

DEFINE_DELTAT(mydeltat, mix_domain)
{
    real dt_return = 0.0;

    real dt_cap = 0.0;

    real cflmax = cflvel_global * CURRENT_TIMESTEP;
    real dxf_min_cube = dxf_min_global * dxf_min_global * dxf_min_global;

    dt_max = CSF_CTRL * sqrt(0.5 * (RHO_g + RHO_l) * dxf_min_cube /
                             (2 * M_PI * SEGMA));
    if (dt_max > DT_MAX_GLOBAL)
    {
        dt_max = DT_MAX_GLOBAL;
    }

    dt_cap = (vofmin < 0.5) ? dt_max : DT_MAX_GLOBAL;

    /* Start from the capillary limit even with an initially pure liquid. */
    if (!dt_seeded || time.current_dt <= 0.0 || time.current_dt > dt_cap)
    {
        time.current_dt = DT_SEED_FRAC * dt_max;
        dt_seeded = 1;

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

    time.physical_time = CURRENT_TIME;
    time.current_step = N_TIME;
    time.cfl_max = cflmax;

    if (vofmin < 0.5)
    {
        times_control_dt(&time, cflmax, CFL_WITH, dt_max);
    }
    else
    {
        times_control_dt(&time, cflmax, CFL_WO, DT_MAX_GLOBAL);
    }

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
    char *path = "/mydata";
    times_hdf5_save(&time, filename, path);
}

DEFINE_RW_HDF_FILE(read_structs_data, filename)
{
    char *path = "/mydata";

    /* A steady restart lacks controller history. Re-seed only on missing data. */
    time.current_dt = -1.0;
    times_hdf5_load(&time, filename, path);

    dt_seeded = (time.current_dt >= 0.0) ? 1 : 0;
}
