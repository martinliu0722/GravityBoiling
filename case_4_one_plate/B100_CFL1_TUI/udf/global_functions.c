#include "myglobal.h"

void global_pointers_init(GlobalPointers *gp)
{
#if !RP_HOST
    gp->mix_domain = Get_Domain(1);
    if (gp->mix_domain == NULL)
    {
        Error("global_pointers_init: Get_Domain(1) returned NULL (no fluid mixture domain).");
    }

    gp->cell_th = Lookup_Thread(gp->mix_domain, FLUID_ID);
    if (gp->cell_th == NULL)
    {
        Error("global_pointers_init: FLUID_ID %d not found; check the fluid cell zone ID in myglobal.h.",
              FLUID_ID);
    }
#endif
}

real clamp_nonneg(real value, real upper)
{
    if (value != value)
        return 0.0;
    if (value < 0.0)
        return 0.0;
    if (value > upper)
        return upper;
    return value;
}

/* Cell width = twice the minimum centroid-to-face-centroid distance. */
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
            }
        }
        end_c_loop(cell, cell_th)
    }

    dxf_min_global = dmin_loc;
    dxf_max_global = dmax_loc;

#if RP_NODE
    dxf_min_global = PRF_GRLOW1(dxf_min_global);
    dxf_max_global = PRF_GRHIGH1(dxf_max_global);
#endif

    Message0("@mesh: dxf_min = %.3e  dxf_max = %.3e  ratio = %.1f\n",
             dxf_min_global, dxf_max_global, dxf_max_global / dxf_min_global);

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
#endif

    dxf_ready = 1;
}

void get_maxmin(GlobalPointers *gp, real *umax, real *vofmin, real *cflvel)
{
#if !RP_HOST
    cell_t cell;
    Domain *mix_domain = gp->mix_domain;
    Thread *cell_th = gp->cell_th;
    Thread *liq_th = NULL;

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
            liq_th = THREAD_SUB_THREAD(cell_th, liq_phase_index);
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

                if (vel_mag > (*umax))
                {
                    (*umax) = vel_mag;
                }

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
            }
        }
        end_c_loop(cell, cell_th)
    }

#if RP_NODE

    (*umax) = PRF_GRHIGH1(*umax);
    (*vofmin) = PRF_GRLOW1(*vofmin);
    (*cflvel) = PRF_GRHIGH1(*cflvel);
#endif

#endif
}
