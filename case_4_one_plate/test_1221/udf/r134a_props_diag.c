/* ==================== [13/17] r134a_props_diag.c ==================== */
#include "myglobal.h"
#include "fluidprops.h"

/*
 * Header: myglobal.h + fluidprops.h
 * Name: r134a_props_diag
 * Function: DEFINE_ON_DEMAND(r134a_props_report) - on-demand diagnostic for the
 *           fixed 480 kPa T_sat / h_fg path:
 *           - samples every R134A_DIAG_SAMPLE_STRIDE-th fluid cell and prints
 *             cell id, p_abs, T_sat, h_fg (sampling only, NOT a full per-cell
 *             dump - user ruling 2026-12-14);
 *           - reduces local p_abs min / sum / count across partitions and
 *             prints the global min / mean / max, the T_sat / h_fg evaluated at
 *             the pressure extremes, and the 480 kPa rated-state reference;
 *           - prints the solver-path range counters READ-ONLY via
 *             r134a_props_range_stats() (this file never increments them).
 *
 * Parallel notes:
 * - whole body under #if !RP_HOST (host owns no mesh), mirroring Debug_message;
 * - interior-only loop begin_c_loop_int: the p_abs sum/count would otherwise be
 *   double-counted on partition mirror cells (G4 finding, 2026-11-19);
 * - the PRF reductions are called unconditionally on every node (no early
 *   return before them); serial needs no reduction;
 * - Message0 = node-0 output, so sample rows come from partition 0 only and the
 *   range counters (file-static per process) reflect the node-0 partition; the
 *   p_abs min/mean/max ARE globally reduced.
 *
 * Notes:
 * - the DEFINE_ON_DEMAND shell is ALWAYS defined: Fluent's resolve.exe scans
 *   the source statically and registers r134a_props_report in udf_names.c, so
 *   wrapping the DEFINE itself in #if FLUID_R134A breaks the water build with
 *   LNK2001 (found by the Task 5 water regression).  The R134a body is gated
 *   inside the shell instead (water build prints one line and returns);
 * - domain/zone looked up locally (Get_Domain(1) + FLUID_ID) so no extern gp is
 *   needed; a wrong FLUID_ID fails loudly via Error().
 *
 * Called by: the user (TUI: /define/user-defined/on-demand r134a_props_report).
 */
DEFINE_ON_DEMAND(r134a_props_report)
{
#if !RP_HOST
#if FLUID_R134A
    cell_t cell;
    Domain *mix_domain = Get_Domain(1);
    Thread *cell_th;
    long idx = 0;    /* fluid-cell counter for the sample stride */
    int n_cells = 0; /* local fluid-cell count (fits int) */
    real p;
    real p_min = 1.0e300;
    real p_max = -1.0e300;
    real p_sum = 0.0;
    real mean;
    long n_out = 0, n_nonpos = 0; /* range stats (read-only) */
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
            /* Interior-only loop: see header (partition mirror double-count). */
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
    /* Collective: every node must reach these, empty partition or not. */
    p_min = PRF_GRLOW1(p_min);
    p_max = PRF_GRHIGH1(p_max);
    p_sum = PRF_GRSUM1(p_sum);
    n_cells = PRF_GISUM1(n_cells);
#endif

    mean = (n_cells > 0) ? (p_sum / (real)n_cells) : (real)0.0;
    Message0("@props: fluid cells=%d  p_abs min=%.6e mean=%.6e max=%.6e Pa\n",
             n_cells, (double)p_min, (double)mean, (double)p_max);

    /*
     * Solver-path counters: read-only, call counts since load/restart
     * (not cell counts; node-0 partition only in parallel).
     */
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
#else /* !FLUID_R134A */
    Message0("@props: water build (FLUID_R134A=0): r134a_props_report is disabled.\n");
#endif /* FLUID_R134A */
#endif /* !RP_HOST */
}
