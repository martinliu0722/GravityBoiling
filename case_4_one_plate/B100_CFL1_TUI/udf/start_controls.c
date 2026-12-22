/* Packaging only. Called by TUI after steady data import or t0 reload.
 * No solver hooks. Do not call set_start_controls on a later restart. */
#include "udf.h"
DEFINE_ON_DEMAND(set_start_controls)
{
#if !RP_NODE
    RP_Set_Real("physical-time-step", 2.0e-5);
    RP_Set_Real("physical-time-step-m1", 2.0e-5);
    RP_Set_Real("max-flow-time", 5.0);
    Message("B100 start controls: dt=%g, dt_m1=%g, max flow time=%g\n",
        RP_Get_Real("physical-time-step"), RP_Get_Real("physical-time-step-m1"),
        RP_Get_Real("max-flow-time"));
#endif
}
