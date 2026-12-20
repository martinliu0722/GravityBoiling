/* ==================== [6/17] global_pointers_init.c ==================== */
#include "myglobal.h"

/*
 * Header: myglobal.h
 * Name: global_pointers_init
 * Function: fills the GlobalPointers structure with the mixture domain
 *           (Get_Domain(1)) and the fluid cell thread looked up by FLUID_ID
 *           (myglobal.h).
 *
 * Notes:
 * - the whole body is wrapped in #if !RP_HOST: the host process owns no
 *   mesh, so the pointers stay untouched there (every caller still passes a
 *   valid struct);
 * - a wrong FLUID_ID is a fatal Error() (message names the macro), so a case
 *   with a different fluid cell zone ID fails loudly on the first call
 *   instead of writing into an arbitrary zone;
 * - cheap and idempotent: called at the top of DEFINE_INIT and DEFINE_ADJUST.
 *
 * Called by: DEFINE_INIT(patch), DEFINE_ADJUST(adjust) in main.c.
 */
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
