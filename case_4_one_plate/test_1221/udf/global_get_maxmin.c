/* ==================== [5/17] global_get_maxmin.c ==================== */
#include "myglobal.h"

/*
 * Header: myglobal.h
 * Name: get_maxmin
 * Function: Collects and synchronizes maximum velocity, minimum vof and the
 *           worst-cell CFL velocity data across all compute nodes in a
 *           parallel computing environment.
 *
 * Input parameters:
 * - umax   : pointer to store the maximum velocity magnitude
 * - vofmin : pointer to store the minimum LIQUID vof (C_VOF of liq_phase_index)
 * - cflvel : pointer to store max over cells of |vel|/dxf_cell (1/s), i.e.
 *            the true worst-cell CFL velocity (P1: replaces the old global
 *            umax/dxf_min combination, which paired values from different
 *            cells and was structurally over-conservative on graded meshes)
 *
 * The function:
 * 1. Loops through all fluid cells in the domain
 * 2. Calculates local velocity magnitude in each cell
 * 3. Refreshes maximum velocity if current magnitude is larger
 * 4. Divides by the local cell size (udm_dxf cache, fallback dxf_min_global)
 * 5. Synchronizes all three extrema across all compute nodes
 *
 * Note: This function handles both 2D and 3D cases using RP_3D macro.
 */
void get_maxmin(GlobalPointers *gp, real *umax, real *vofmin, real *cflvel)
{
#if !RP_HOST /* perform on NODES only */
    cell_t cell;
    Domain *mix_domain = gp->mix_domain;
    Thread *cell_th = gp->cell_th;
    Thread *liq_th = NULL; /* reassigned to the loop zone's phase thread (multi-zone safe) */

    real vel_mag = 0.0;
    real vofl = 0.0;
    real dxf_cell = 0.0;
    real cflvel_loc = 0.0;

    *umax = 0.0;
    *vofmin = 1.0;
    *cflvel = 0.0;

    thread_loop_c(cell_th, mix_domain)
    {
        if (FLUID_THREAD_P(cell_th))
        {
            liq_th = THREAD_SUB_THREAD(cell_th, liq_phase_index); /* per-zone phase thread */
        }
        begin_c_loop(cell, cell_th)
        {
            if (FLUID_THREAD_P(cell_th))
            {
#if RP_3D
                {
                    real u = C_U(cell, cell_th);
                    real v = C_V(cell, cell_th);
                    real w = C_W(cell, cell_th);
                    vel_mag = sqrt(u * u + v * v + w * w);
                }
#else
                {
                    real u = C_U(cell, cell_th);
                    real v = C_V(cell, cell_th);
                    vel_mag = sqrt(u * u + v * v);
                }
#endif
                vofl = C_VOF(cell, liq_th);
                /* Find maximum velocity in fluid domain for CFL condition */
                if (vel_mag > (*umax))
                {
                    (*umax) = vel_mag;
                }
                /*
                 * True worst-cell CFL velocity: local |vel| / local cell size.
                 * On a uniform mesh dxf_cell == dxf_min_global everywhere, so
                 * this reduces exactly to umax/dxf_min_global.
                 */
                dxf_cell = C_UDMI(cell, cell_th, udm_dxf);
                if (dxf_cell <= 0.0)
                    dxf_cell = (dxf_min_global > 0.0) ? dxf_min_global : 1.0e-12;
                cflvel_loc = vel_mag / dxf_cell;
                if (cflvel_loc > (*cflvel))
                {
                    (*cflvel) = cflvel_loc;
                }
                if (vofl < (*vofmin))
                {
                    (*vofmin) = vofl;
                }
            } /* end of fluid cells */
        }
        end_c_loop(cell, cell_th)
    } /* end of thread loop c */

#if RP_NODE
    /* Get global maximum of all marked cells on all compute nodes */
    (*umax) = PRF_GRHIGH1(*umax);
    (*vofmin) = PRF_GRLOW1(*vofmin);
    (*cflvel) = PRF_GRHIGH1(*cflvel);
#endif

#endif
}
