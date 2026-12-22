#include "myglobal.h"
#include "r134a_props_config.h"

#if R134A_VARIABLE_SAT
#include "r134a_table.h"
static void interpolate(real p, real *ts, real *hf)
{
    int lo=0, hi=R134A_NTAB-1;
    real w;
    while (hi-lo>1) {
        int mid=(hi+lo)/2;
        if (sat_table[mid].p_sat<=p) lo=mid;
        else hi=mid;
    }
    w=(p-sat_table[lo].p_sat)/(sat_table[hi].p_sat-sat_table[lo].p_sat);
    *ts=sat_table[lo].T_sat+w*(sat_table[hi].T_sat-sat_table[lo].T_sat);
    *hf=sat_table[lo].h_fg+w*(sat_table[hi].h_fg-sat_table[lo].h_fg);
}

#endif

/* The diagnostic path shares the solver formula without updating counters. */
static SatProps saturation(real p)
{
    SatProps sp;
    if (!isfinite(p))
        Error("R134a: non-finite absolute pressure.\n");
#if R134A_VARIABLE_SAT
    sp.p_sat = MAX(R134A_TABLE_MIN, MIN(p, R134A_TABLE_MAX));
    interpolate(sp.p_sat, &sp.T_sat, &sp.h_fg);
    if (!isfinite(sp.T_sat) || !isfinite(sp.h_fg) || sp.T_sat<=0 || sp.h_fg<=0)
        Error("R134a: invalid saturation properties.\n");
#else
    sp.p_sat = R134A_CONST_P_REF;
    sp.T_sat = R134A_CONST_TSAT;
    sp.h_fg = R134A_CONST_H_FG;
#endif
    return sp;
}

real r134a_tsat(real p) { return saturation(p).T_sat; }
real r134a_hfg(real p) { return saturation(p).h_fg; }

static long r134a_n_out_of_range = 0;
static long r134a_n_nonpos = 0;
static double r134a_p_seen_min = 1.0e300;
static double r134a_p_seen_max = -1.0e300;

void r134a_props_range_stats(long *n_out_of_range, long *n_nonpos,
                             real *p_min_seen, real *p_max_seen)
{
    if (n_out_of_range) *n_out_of_range = r134a_n_out_of_range;
    if (n_nonpos) *n_nonpos = r134a_n_nonpos;

    if (p_min_seen)
        *p_min_seen = (r134a_p_seen_min < 0.5e300)
                          ? (real)r134a_p_seen_min
                          : (real)0.0;
    if (p_max_seen)
        *p_max_seen = (r134a_p_seen_max > -0.5e300)
                          ? (real)r134a_p_seen_max
                          : (real)0.0;
}

void fluidprops_sat(real p_abs, SatProps *sp)
{
    *sp = saturation(p_abs);
    if (p_abs<R134A_TABLE_MIN || p_abs>R134A_TABLE_MAX) ++r134a_n_out_of_range;
    if (p_abs<=0) ++r134a_n_nonpos;
    else {
        if (p_abs<r134a_p_seen_min) r134a_p_seen_min=p_abs;
        if (p_abs>r134a_p_seen_max) r134a_p_seen_max=p_abs;
    }
}

DEFINE_ON_DEMAND(r134a_props_report)
{
#if !RP_HOST
    cell_t cell;
    Domain *mix_domain = Get_Domain(1);
    Thread *cell_th;
    long idx = 0;
    int n_cells = 0;
    real p;
    real p_min = 1.0e300;
    real p_max = -1.0e300;
    real p_sum = 0.0;
    real mean;
    long n_out = 0, n_nonpos = 0;
    real p_seen_min = 0.0, p_seen_max = 0.0;
    real t_lo, h_lo, t_hi, h_hi, t_ref, h_ref;

    if (mix_domain == NULL)
    {
        Error("r134a_props_report: Get_Domain(1) returned NULL (no fluid mixture domain).");
    }
    cell_th = Lookup_Thread(mix_domain, FLUID_ID);
    if (cell_th == NULL)
    {
        Error("r134a_props_report: FLUID_ID %d not found; check the fluid cell zone ID in myglobal.h.",
              FLUID_ID);
    }

    Message0("@props: === r134a_props_report (on-demand) ===\n");
    Message0("@props: sample stride = %d fluid cells\n", R134A_DIAG_SAMPLE_STRIDE);

    thread_loop_c(cell_th, mix_domain)
    {
        if (FLUID_THREAD_P(cell_th))
        {
            begin_c_loop_int(cell, cell_th)
            {
                p = ABS_P(C_P(cell, cell_th), op_press);
                if (p < p_min)
                    p_min = p;
                if (p > p_max)
                    p_max = p;
                p_sum += p;
                n_cells++;
                if ((idx % R134A_DIAG_SAMPLE_STRIDE) == 0)
                {
                    Message0("@props: sample cell=%ld p=%.6e T_sat=%.6f h_fg=%.6e\n",
                             (long)C_ID(cell, cell_th), p,
                             (double)r134a_tsat(p), (double)r134a_hfg(p));
                }
                idx++;
            }
            end_c_loop(cell, cell_th)
        }
    }

#if RP_NODE

    p_min = PRF_GRLOW1(p_min);
    p_max = PRF_GRHIGH1(p_max);
    p_sum = PRF_GRSUM1(p_sum);
    n_cells = PRF_GISUM1(n_cells);
#endif

    mean = (n_cells > 0) ? (p_sum / (real)n_cells) : (real)0.0;
    Message0("@props: fluid cells=%d  p_abs min=%.6e mean=%.6e max=%.6e Pa\n",
             n_cells, (double)p_min, (double)mean, (double)p_max);

    r134a_props_range_stats(&n_out, &n_nonpos, &p_seen_min, &p_seen_max);
    Message0("@props: solver range stats (calls since load, node-0 part.): out_of_range=%ld nonpos=%ld\n",
             n_out, n_nonpos);
    Message0("@props: solver observed p: min=%.6e max=%.6e Pa\n",
             (double)p_seen_min, (double)p_seen_max);

    if (n_cells > 0)
    {
        t_lo = r134a_tsat(p_min);
        h_lo = r134a_hfg(p_min);
        t_hi = r134a_tsat(p_max);
        h_hi = r134a_hfg(p_max);
        Message0("@props: at p_min: T_sat=%.6f K  h_fg=%.6e J/kg\n",
                 (double)t_lo, (double)h_lo);
        Message0("@props: at p_max: T_sat=%.6f K  h_fg=%.6e J/kg\n",
                 (double)t_hi, (double)h_hi);
    }
    else
    {
        Message0("@props: no fluid cells found (check FLUID_ID / case)\n");
    }

    t_ref = r134a_tsat((real)R134A_CONST_P_REF);
    h_ref = r134a_hfg((real)R134A_CONST_P_REF);
    Message0("@props: at %.0f Pa ref: T_sat=%.6f K (rated const %.6f)  h_fg=%.6e J/kg (rated const %.6e)\n",
             (double)R134A_CONST_P_REF, (double)t_ref, (double)R134A_CONST_TSAT,
             (double)h_ref, (double)R134A_CONST_H_FG);
#endif
}
