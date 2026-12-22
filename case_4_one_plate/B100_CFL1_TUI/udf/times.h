#ifndef TIMES_H
#define TIMES_H

#include "myglobal.h"

#define CFL_HIST_SIZE 10

typedef struct Times
{
    real physical_time;                 // physical time
    int nhist;                          // CFL number history index
    real cfl_max;                       // maximum CFL number
    real coef_inc;                      // increase time step coefficient
    real coef_dec;                      // decrease time step coefficient
    int istep_inc;                      // last time step when increasing
    int current_step;                   // current simulation time step
    real current_dt;                    // current time step
    real cfl_hist[CFL_HIST_SIZE];       // CFL history array
} Times;

void times_init(Times *times);
void times_control_dt(Times *times, real current_cfl, real target_cfl, real dt_max);

void times_hdf5_save(Times *times, char *filename, char *path);
void times_hdf5_load(Times *times, char *filename, char *path);

#endif
