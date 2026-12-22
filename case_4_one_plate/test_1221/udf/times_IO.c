/* ==================== [17/17] times_IO.c ==================== */
#include "times.h"

/* ------------------------ CFF hdf5 IO functions come below ------------------------ */

/*
 * Note: Write_Complete_User_Dataset can only be called ONCE in the
 * DEFINE_RW_HDF_FILE macro.
 *
 * This UDF no longer writes a complete dataset (the plantseed structure I/O of
 * v1.x was removed in v2.0), so the Times structure is stored with
 * Write_User_Attributes only.
 *
 * Keep that order if a complete dataset is ever added again:
 * Write_Complete_User_Dataset must be called before any Write_User_Attributes
 * call in the same macro.
 */
void times_hdf5_save(Times *times, char *filename, char *path)
{
    /*
     * Note: the number of cfl_hist entries should be aligned with the size of
     * cfl_hist in times.h.  Probably, there is a better way to do this.
     */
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
    /*
     * Note: the number of cfl_hist entries should be aligned with the size of
     * cfl_hist in times.h.  The data type should be pointer to real.
     */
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
        NULL); /* end of the list */

    /* Sanitize nhist so the cfl_hist index can never fall outside [0, CFL_HIST_SIZE-1]. */
    if (times->nhist < 0)
        times->nhist = 0;
    if (times->nhist > CFL_HIST_SIZE - 1)
        times->nhist = CFL_HIST_SIZE - 1;
}

/* ------------------------- Standard IO functions come below ------------------------ */

/*
 * DEAD CODE (text snapshot I/O): the DEFINE_RW_HDF_FILE macros in main.c only
 * call times_hdf5_save / times_hdf5_load.  Kept for reference; do not wire them
 * in without also handling the single-precision fscanf("%lf") warning.
 */
/*
 * Header: times.h
 * Name: times_save
 * Function: save the times data to a file
 * Input parameters:
 * - times    : pointer to the Times structure
 * - filename : name of the file to save the data
 */
void times_save(Times *times, char *filename)
{
#if !RP_HOST
    FILE *file = fopen(filename, "w");
    if (file == NULL)
    {
        Error("Error: Could not open file %s for writing.\n", filename);
        return;
    }

    /* Write the header. */
    fprintf(file, "physical_time\t nhist\t cfl_max\t coef_inc\t coef_dec\t istep_inc\t current_step\t current_dt\t cfl_hist[]\n");

    /* Write the basic data. */
    fprintf(file, "%.6f\t %d\t %.6f\t %.6f\t %.6f\t %d\t %d\t %.6f\t",
            times->physical_time,
            times->nhist,
            times->cfl_max,
            times->coef_inc,
            times->coef_dec,
            times->istep_inc,
            times->current_step,
            times->current_dt);

    /* Write the CFL history array. */
    for (int i = 0; i < CFL_HIST_SIZE; i++)
    {
        fprintf(file, "%.6f ", times->cfl_hist[i]);
    }
    fprintf(file, "\n");

    fclose(file);
    Message0("Times data saved to %s successfully.\n", filename);
#endif /* !RP_HOST */
}

/*
 * Header: times.h
 * Name: times_load
 * Function: load the times data from a file
 * Input parameters:
 * - times    : pointer to the Times structure
 * - filename : name of the file to load the data
 */
void times_load(Times *times, char *filename)
{
#if !RP_HOST
    FILE *file = fopen(filename, "r");
    if (file == NULL)
    {
        Error("Error: Could not open file %s for reading.\n", filename);
        return;
    }

    /* Skip the header. */
    char header[256];
    fgets(header, sizeof(header), file);

    /* Read the basic data. */
    fscanf(file, "%lf %d %lf %lf %lf %d %d %lf",
           &times->physical_time,
           &times->nhist,
           &times->cfl_max,
           &times->coef_inc,
           &times->coef_dec,
           &times->istep_inc,
           &times->current_step,
           &times->current_dt);

    /* Sanitize nhist so the cfl_hist index can never fall outside [0, CFL_HIST_SIZE-1]. */
    if (times->nhist < 0)
        times->nhist = 0;
    if (times->nhist > CFL_HIST_SIZE - 1)
        times->nhist = CFL_HIST_SIZE - 1;

    /* Read the CFL history array. */
    for (int i = 0; i < CFL_HIST_SIZE; i++)
    {
        fscanf(file, "%lf", &times->cfl_hist[i]);
    }
    fclose(file);
    Message0("Times data loaded from %s successfully.\n", filename);
#endif /* !RP_HOST */
}
