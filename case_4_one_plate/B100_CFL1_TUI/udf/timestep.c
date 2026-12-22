#include "times.h"

void times_init(Times *times)
{
#if !RP_HOST
    times->physical_time = 0.0;
    times->nhist = 0;
    times->cfl_max = 0.0;
    times->coef_inc = 1.2;
    times->coef_dec = 0.5;
    times->istep_inc = 0;
    times->current_step = 0;
    times->current_dt = 0.1;
    memset(times->cfl_hist, 0, sizeof(times->cfl_hist));

    Message0("Times initialized successfully with dt=%.6f.\n", times->current_dt);
#endif
}

void times_control_dt(Times *time, real current_cfl, real target_cfl, real dt_max)
{
#if !RP_HOST
    if (time->nhist >= 0)
    {
        time->nhist++;
    }

    int nhist = time->nhist;

    if (nhist == CFL_HIST_SIZE)
    {
        for (int ihist = 1; ihist < CFL_HIST_SIZE; ihist++)
        {
            real val = time->cfl_hist[ihist];
            time->cfl_hist[ihist - 1] = val;
        }
    }

    time->cfl_hist[nhist - 1] = current_cfl;

    real d_t = time->current_dt;

    if (current_cfl >= target_cfl)
    {
        real dt_new = MIN(dt_max, (target_cfl / current_cfl) * d_t);
        dt_new = MAX(time->coef_dec * d_t, dt_new);

        dt_new = MIN(dt_new, MIN(d_t, dt_max));
        time->current_dt = dt_new;
        Message0("@control_dt; decrease dt: dt = %f\n", dt_new);
    }
    else if (d_t > dt_max)
    {
        real dt_new = MIN(d_t, dt_max);
        time->current_dt = dt_new;
        Message0("@control_dt; decrease dt: dt = %f\n", dt_new);
    }
    else if (nhist == CFL_HIST_SIZE)
    {
        int iexceed = 0;
        for (int ihist = 0; ihist < CFL_HIST_SIZE; ihist++)
        {
            if (time->cfl_hist[ihist] >= target_cfl)
            {
                iexceed = 1;
                break;
            }
        }

        if (iexceed == 0 && time->current_step >= time->istep_inc + 8)
        {
            real factor = target_cfl / (current_cfl + pico);
            real dt_new = MIN(time->coef_inc * d_t, factor * d_t);
            dt_new = MIN(dt_new, dt_max);
            if (dt_new > d_t)
            {
                time->current_dt = dt_new;
                time->istep_inc = time->current_step;
                Message0("@control_dt; increase dt: dt = %f\n", dt_new);
            }
        }
    }

    if (nhist == CFL_HIST_SIZE)
    {
        time->nhist--;
    }
#endif
}

void times_hdf5_save(Times *times, char *filename, char *path)
{
    Write_User_Attributes(filename, path,
        "physical_time", MPT_DOUBLE, times->physical_time,
        "nhist", MPT_INT, times->nhist,
        "cfl_max", MPT_DOUBLE, times->cfl_max,
        "coef_inc", MPT_DOUBLE, times->coef_inc,
        "coef_dec", MPT_DOUBLE, times->coef_dec,
        "istep_inc", MPT_INT, times->istep_inc,
        "current_step", MPT_INT, times->current_step,
        "current_dt", MPT_DOUBLE, times->current_dt,
        "cfl_hist[0]", MPT_DOUBLE, times->cfl_hist[0],
        "cfl_hist[1]", MPT_DOUBLE, times->cfl_hist[1],
        "cfl_hist[2]", MPT_DOUBLE, times->cfl_hist[2],
        "cfl_hist[3]", MPT_DOUBLE, times->cfl_hist[3],
        "cfl_hist[4]", MPT_DOUBLE, times->cfl_hist[4],
        "cfl_hist[5]", MPT_DOUBLE, times->cfl_hist[5],
        "cfl_hist[6]", MPT_DOUBLE, times->cfl_hist[6],
        "cfl_hist[7]", MPT_DOUBLE, times->cfl_hist[7],
        "cfl_hist[8]", MPT_DOUBLE, times->cfl_hist[8],
        "cfl_hist[9]", MPT_DOUBLE, times->cfl_hist[9],
        NULL);
}

void times_hdf5_load(Times *times, char *filename, char *path)
{
    Read_User_Attributes(filename, path,
        "physical_time", MPT_DOUBLE, &(times->physical_time),
        "nhist", MPT_INT, &(times->nhist),
        "cfl_max", MPT_DOUBLE, &(times->cfl_max),
        "coef_inc", MPT_DOUBLE, &(times->coef_inc),
        "coef_dec", MPT_DOUBLE, &(times->coef_dec),
        "istep_inc", MPT_INT, &(times->istep_inc),
        "current_step", MPT_INT, &(times->current_step),
        "current_dt", MPT_DOUBLE, &(times->current_dt),
        "cfl_hist[0]", MPT_DOUBLE, &(times->cfl_hist[0]),
        "cfl_hist[1]", MPT_DOUBLE, &(times->cfl_hist[1]),
        "cfl_hist[2]", MPT_DOUBLE, &(times->cfl_hist[2]),
        "cfl_hist[3]", MPT_DOUBLE, &(times->cfl_hist[3]),
        "cfl_hist[4]", MPT_DOUBLE, &(times->cfl_hist[4]),
        "cfl_hist[5]", MPT_DOUBLE, &(times->cfl_hist[5]),
        "cfl_hist[6]", MPT_DOUBLE, &(times->cfl_hist[6]),
        "cfl_hist[7]", MPT_DOUBLE, &(times->cfl_hist[7]),
        "cfl_hist[8]", MPT_DOUBLE, &(times->cfl_hist[8]),
        "cfl_hist[9]", MPT_DOUBLE, &(times->cfl_hist[9]),
        NULL);

    if (times->nhist < 0)
        times->nhist = 0;
    if (times->nhist > CFL_HIST_SIZE - 1)
        times->nhist = CFL_HIST_SIZE - 1;
}
