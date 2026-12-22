/* ==================== [3/17] global_cell_scale.c ==================== */
#include "myglobal.h"

/*
 * Header: myglobal.h
 * Name: global_cell_scale
 * Function: Measures the local cell length scale ONCE (first DEFINE_ADJUST)
 *           and caches it per fluid cell in udm_dxf:
 *               dxf_cell = 2 * min_f |C_CENTROID(cell) - F_CENTROID(face)|
 *           i.e. the full width of the cell along its narrowest direction.
 *
 * Why the narrowest direction:
 * - on the uniform reference mesh every cell has the same width, so every
 *   consumer (smear_diff, CFL, dt_max) reduces to the baseline constant
 *   behavior (regression anchor);
 * - for CFL it is the most conservative direction (narrowest = most dangerous);
 * - the interface normal is unknown, so the minimum width guarantees any
 *   interface orientation is resolved by at least one cell layer.
 *
 * Outputs (globals defined in main.c):
 * - dxf_min_global / dxf_max_global : min/max over all fluid cells (reduced)
 * - dxf_ready : set to 1 on host AND nodes at the end
 *
 * Also prints the P3 mesh health report (@mesh lines, node-0 only) and
 * advisory warnings when the mesh deviates from the calibration assumptions.
 *
 * Parallel notes:
 * - all mesh access is wrapped in #if !RP_HOST;
 * - PRF_GRLOW1/PRF_GRHIGH1 sit inside #if RP_NODE and are reached by every
 *   node (no early return before the reduction), mirroring get_maxmin;
 * - the host copies of dxf_min/max_global are synced by node_to_host_real_1
 *   in DEFINE_ADJUST right after this call (advisory only).
 *
 * Called by: DEFINE_ADJUST(adjust) in main.c, guarded by (!dxf_ready).
 */
void global_cell_scale(GlobalPointers *gp)
{
#if !RP_HOST
    cell_t cell;
    face_t face;
    int n;
    Domain *mix_domain = gp->mix_domain;
    Thread *cell_th = gp->cell_th;
    Thread *ft = NULL;

    real xc[ND_ND];
    real xf[ND_ND];
    real dx, dy;
#if RP_3D
    real dz;
#endif
    real dist;
    real dmin;
    real dxf_cell;
    real dmin_loc = 1.0e30;
    real dmax_loc = 0.0;

    /*
     * Unit diagnostics only: preserve one known cell and the minimum-width
     * cell, including its nearest face, for comparison with Fluent's scaled
     * Domain Extents.  These values are printed after the global reduction.
     */
    int first_fluid_cell = 1;
    real first_xc[ND_ND] = {0.0};
    real first_dxf = 0.0;
    real first_volume = 0.0;
    real min_xc[ND_ND] = {0.0};
    real min_xf[ND_ND] = {0.0};
    real min_dxf = 0.0;
    real min_dist = 0.0;
    real min_volume = 0.0;
    int min_cell_id = -1;

    thread_loop_c(cell_th, mix_domain)
    {
        begin_c_loop(cell, cell_th)
        {
            if (FLUID_THREAD_P(cell_th))
            {
                C_CENTROID(xc, cell, cell_th);

                /* Distance from the cell center to the nearest face center */
                dmin = 1.0e30;
                c_face_loop(cell, cell_th, n)
                {
                    face = C_FACE(cell, cell_th, n);
                    ft = C_FACE_THREAD(cell, cell_th, n);
                    F_CENTROID(xf, face, ft);

#if RP_3D
                    dx = xc[0] - xf[0];
                    dy = xc[1] - xf[1];
                    dz = xc[2] - xf[2];
                    dist = sqrt(dx * dx + dy * dy + dz * dz);
#else
                    dx = xc[0] - xf[0];
                    dy = xc[1] - xf[1];
                    dist = sqrt(dx * dx + dy * dy);
#endif
                    if (dist < dmin)
                    {
                        dmin = dist;
#if RP_3D
                        min_xf[0] = xf[0];
                        min_xf[1] = xf[1];
                        min_xf[2] = xf[2];
#else
                        min_xf[0] = xf[0];
                        min_xf[1] = xf[1];
#endif
                    }
                }

                dxf_cell = 2.0 * dmin;
                /* Guard degenerate cells against div-by-zero downstream. */
                if (dxf_cell < 1.0e-12)
                    dxf_cell = 1.0e-12;
                C_UDMI(cell, cell_th, udm_dxf) = dxf_cell;

                if (first_fluid_cell)
                {
                    first_fluid_cell = 0;
#if RP_3D
                    first_xc[0] = xc[0];
                    first_xc[1] = xc[1];
                    first_xc[2] = xc[2];
#else
                    first_xc[0] = xc[0];
                    first_xc[1] = xc[1];
#endif
                    first_dxf = dxf_cell;
                    first_volume = C_VOLUME(cell, cell_th);
                }

                if (dxf_cell < dmin_loc)
                {
                    dmin_loc = dxf_cell;
                    /*
                     * C_IDENT is NOT a Fluent API (verified: absent from the
                     * whole v221 tree) and never compiled in host builds
                     * (#if !RP_HOST), so the node builds failed with LNK2019.
                     * Use the partition-local cell index instead; the
                     * @unit-check print is local by design ("local min cell
                     * id").
                     */
                    min_cell_id = cell;
                    min_dxf = dxf_cell;
                    min_dist = dmin;
                    min_volume = C_VOLUME(cell, cell_th);
#if RP_3D
                    min_xc[0] = xc[0];
                    min_xc[1] = xc[1];
                    min_xc[2] = xc[2];
#else
                    min_xc[0] = xc[0];
                    min_xc[1] = xc[1];
#endif
                }
                if (dxf_cell > dmax_loc)
                    dmax_loc = dxf_cell;
            } /* end of fluid cells */
        }
        end_c_loop(cell, cell_th)
    } /* end of thread loop c */

    /*
     * Assign first, then reduce in place (serial keeps the local value,
     * which is already global; nodes reduce across partitions).
     */
    dxf_min_global = dmin_loc;
    dxf_max_global = dmax_loc;

#if RP_NODE
    dxf_min_global = PRF_GRLOW1(dxf_min_global);
    dxf_max_global = PRF_GRHIGH1(dxf_max_global);
#endif

    /* -------------------- P3: mesh health report -------------------- */
    Message0("@mesh: dxf_min = %.3e  dxf_max = %.3e  ratio = %.1f\n",
             dxf_min_global, dxf_max_global, dxf_max_global / dxf_min_global);

    /*
     * Unit audit: raw UDF coordinates have no conversion in this routine.
     * Compare @unit-check coordinates with Fluent's post-scale Domain Extents:
     * m -> x about 1.223..1.243; mm -> x about 1223..1243.
     */
#if RP_3D
    Message0("@unit-check: first fluid cell: xc=(%.9e, %.9e, %.9e) m? "
             "dxf_cell=%.9e volume=%.9e\n",
             first_xc[0], first_xc[1], first_xc[2], first_dxf, first_volume);
    Message0("@unit-check: global dxf_min_global=%.9e dxf_max_global=%.9e\n",
             dxf_min_global, dxf_max_global);
    if (min_cell_id >= 0)
    {
        Message0("@unit-check: local min cell id=%d: xc=(%.9e, %.9e, %.9e) "
                 "nearest_xf=(%.9e, %.9e, %.9e) raw_dist=%.9e "
                 "dxf_cell=%.9e volume=%.9e\n",
                 min_cell_id, min_xc[0], min_xc[1], min_xc[2],
                 min_xf[0], min_xf[1], min_xf[2], min_dist,
                 min_dxf, min_volume);
    }
#else
    Message0("@unit-check: first fluid cell: xc=(%.9e, %.9e) m? "
             "dxf_cell=%.9e volume=%.9e\n",
             first_xc[0], first_xc[1], first_dxf, first_volume);
    Message0("@unit-check: global dxf_min_global=%.9e dxf_max_global=%.9e\n",
             dxf_min_global, dxf_max_global);
    if (min_cell_id >= 0)
    {
        Message0("@unit-check: local min cell id=%d: xc=(%.9e, %.9e) "
                 "nearest_xf=(%.9e, %.9e) raw_dist=%.9e "
                 "dxf_cell=%.9e volume=%.9e\n",
                 min_cell_id, min_xc[0], min_xc[1], min_xf[0], min_xf[1],
                 min_dist, min_dxf, min_volume);
    }
#endif

    if (dxf_min_global < 0.5 * dxf_min)
    {
        Message0("@mesh: WARNING - dxf_min %.3e is below 0.5 x dxf_min macro %.3e:\n"
                 "@mesh:          smear coefficient assumptions broken, review the mesh\n",
                 dxf_min_global, (real)dxf_min);
    }
    if (dxf_max_global > 10.0 * dxf_min_global)
    {
        Message0("@mesh: WARNING - dxf_max/dxf_min > 10:\n"
                 "@mesh:          CFL is structurally conservative, check mesh quality\n");
    }
#endif /* !RP_HOST */

    /*
     * Set on host AND nodes so the DEFINE_ADJUST guard fires exactly once
     * and the paired node_to_host_real_1 calls stay collective.
     */
    dxf_ready = 1;
}
