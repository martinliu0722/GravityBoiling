/* ==================== [2/17] fluidprops_sat.c ==================== */
/*
 * fluidprops_sat: R134a saturation properties at a given ABSOLUTE pressure
 * (active when the FLUID_R134A switch in myglobal.h is 1)
 *
 * Fills sp with the R134a saturation properties at the absolute pressure
 * p_abs.  T_sat and h_fg are pressure-DEPENDENT: linear interpolation of a
 * static 31-row table (5...35 C, 1 C step, CoolProp 6.7.0) inside the table
 * range, Clausius-Clapeyron + Watson extrapolation outside it
 * (r134a_tsat / r134a_hfg).  All other properties are the rated 480 kPa
 * constants (r134a_props_config.h) - unchanged by design (spec
 * 2026-12-14-r134a-tsat-hfg-pressure).
 *
 * Notes:
 * - single property source: the same CoolProp run produced the nominal
 *   macros in myglobal.h (P = 4.8e5 Pa) and the constants for the Fluent
 *   Materials panel (two-step plan, step 1), so table, macros and case never
 *   diverge;
 * - pure computation, no Fluent grid/parallel API: safe to call per cell on
 *   host and nodes alike (binary search over 31 rows);
 * - compiles under both FLUID_R134A settings; only the R134a paths call it
 *   (main.c liq_enrg_src; phasechange_macro_interface Pass 1/Pass 2).
 *   The water path (= 0) never calls it;
 * - table row 0 / row 30 are the extrapolation anchors; p <= 0 returns the
 *   row-0 state and is counted (never NaN);
 * - solver-path range counters (out-of-range / non-positive calls, observed
 *   p min/max) are exposed read-only via r134a_props_range_stats() for the
 *   on-demand diagnostic;
 * - the property-mode switch was removed 2026-12-14: only modes are
 *   "T_sat/h_fg follow pressure, everything else rated".
 *
 * Called by: main.c (liq_enrg_src), phasechange_macro_interface.c
 * (Pass 1, Pass 2).
 *
 * Table generated with CoolProp 6.7.0 (gen_r134a_module.py, 2026-11-23);
 * do not hand-edit the rows.  Header note re-touched 2026-11-25, 2026-12-07
 * and 2026-12-14 (comments + function rework; the 31 table rows are
 * unchanged).
 */
#include "fluidprops.h"
#include <math.h>  /* log, pow: out-of-table extrapolation only */

/*
 * R134a saturation table (CoolProp 6.7.0): 5...35 C, 1 C step, 31 rows,
 * ascending p_sat.  Shortest round-trip literals: the double-precision build
 * stores exactly the CoolProp values; the single-precision build rounds to
 * the nearest float, as any real constant does.  Fields per SatProps
 * (fluidprops.h): p_sat [Pa abs], T_sat [K], rho_l, rho_v [kg/m3],
 * h_fg [J/kg], cp_l, cp_v [J/(kg.K)], sigma [N/m].
 *
 * Columns: p_sat, T_sat, rho_l, rho_v, h_fg, cp_l, cp_v, sigma
 */
static const SatProps sat_table[] =
{
    { 349658.60786131525, 278.15, 1278.069990773884, 17.130857490145818, 194740.14867325625, 1355.1559599023276, 920.5946020494216, 0.010730056589626336 },
    { 361978.0947552209, 279.15, 1274.6812855200951, 17.717079155093085, 193951.56908610824, 1358.1058965638083, 925.4414483805135, 0.010591609243005702 },
    { 374626.951095494, 280.15, 1271.276051509, 18.31932220553385, 193157.45569045172, 1361.101082934196, 930.3499003534032, 0.01045351245488459 },
    { 387610.9299080277, 281.15, 1267.853944543617, 18.93794131138521, 192357.7064606738, 1364.1428684269824, 935.3216379650081, 0.01031576905051574 },
    { 400935.82429935876, 282.15, 1264.4146110982726, 19.5732994737375, 191552.2171256911, 1367.2326578022378, 940.3584245738352, 0.010178381908488285 },
    { 414607.4673626444, 283.15, 1260.9576879668566, 20.225768355693226, 190740.8810676301, 1370.3719140014764, 945.4621116766957, 0.01004135396232428 },
    { 428631.7321121105, 284.15, 1257.4828018943397, 20.895728630981726, 189923.58921603748, 1373.5621611663742, 950.6346439754219, 0.009904688202141005 },
    { 443014.5314476042, 285.15, 1253.9895691905638, 21.58357035143505, 189100.22993734106, 1376.8049878551299, 955.8780647576598, 0.009768387676382603 },
    { 457761.8181503698, 286.15, 1250.4775953252524, 22.28969333449434, 188270.68891927434, 1380.1020504714963, 961.1945216180651, 0.009632455493624736 },
    { 472879.58491104934, 287.15, 1246.946474503117, 23.014507572002845, 187434.84904994664, 1383.4550769228608, 966.5862725486426, 0.009496894824456127 },
    { 488373.86439129413, 288.15, 1243.3957892178444, 23.75843366163838, 186592.5902912205, 1386.8658705253179, 972.0556924296762, 0.00936170890344126 },
    { 504250.7293207748, 289.15, 1239.8251097836578, 24.52190326244398, 185743.78954602624, 1390.3363141753048, 977.6052799556716, 0.00922690103116874 },
    { 520516.2926303429, 290.15, 1236.2339938430541, 25.30535957602737, 184888.32051922483, 1393.868374809267, 983.2376650339789, 0.009092474576389979 },
    { 537176.7076234932, 291.15, 1232.6219858492002, 26.109257855126707, 184026.05357158525, 1397.4641081748725, 988.9556166974417, 0.008958432978253454 },
    { 554238.1681872342, 292.15, 1228.9886165213557, 26.934065941375252, 183156.8555664204, 1401.125663939589, 994.7620515764042, 0.00882477974863995 },
    { 571706.9090444488, 293.15, 1225.333402271561, 27.7802648342452, 182280.58970838002, 1404.8552911649788, 1000.6600429798837, 0.008691518474604568 },
    { 589589.2060489894, 294.15, 1221.6558446006804, 28.64834929331734, 181397.11537386276, 1408.6553441779365, 1006.6528306406917, 0.008558652820931892 },
    { 607891.37652555, 295.15, 1217.9554294617292, 29.538828476195675, 180506.28793246378, 1412.5282888732713, 1012.7438311847853, 0.008426186532810949 },
    { 626619.7796568172, 296.15, 1214.2316265882566, 30.452226614587936, 179607.95855882528, 1416.4767094855165, 1018.9366493913055, 0.00829412343863713 },
    { 645780.8169189771, 297.15, 1210.4838887853275, 31.389083731282362, 178701.97403420144, 1420.503315871934, 1025.2350903166175, 0.008162467452948928 },
    { 665380.9325685131, 298.15, 1206.7116511804747, 32.349956400989946, 177788.1765369967, 1424.610951353044, 1031.6431723633564, 0.008031222579507637 },
    { 685426.6141823968, 299.15, 1202.914330431721, 33.33541855827959, 176866.40342146487, 1428.8026011620486, 1038.1651413840702, 0.007900392914529115 },
    { 705924.3932541362, 300.15, 1199.0913238895266, 34.3460623561199, 175936.48698368893, 1433.0814015601502, 1044.8054859187027, 0.007769982650077137 },
    { 726880.8458481305, 301.15, 1195.2420087092173, 35.38249907885493, 174998.25421388214, 1437.4506496810811, 1051.5689536759585, 0.007639996077628683 },
    { 748302.5933160831, 302.15, 1191.365740910133, 36.445360113792646, 174051.5265339628, 1441.9138141753206, 1058.4605693808035, 0.007510437591822446 },
    { 770196.3030768845, 303.15, 1187.4618543773477, 37.53529798596418, 173096.1195192639, 1446.4745467325747, 1065.4856541240074, 0.007381311694402592 },
    { 792568.6894647373, 304.15, 1183.5296598014477, 38.6529874610451, 172131.84260312238, 1451.1366945702093, 1072.6498463651758, 0.007252622998370754 },
    { 815426.5146484326, 305.15, 1179.5684435513492, 39.79912672189342, 171158.49876298718, 1455.9043139857106, 1079.9591247581077, 0.0071243762323605206 },
    { 838776.5896250482, 306.15, 1175.5774664746755, 40.974438624692944, 170175.8841865449, 1460.781685083068, 1087.4198329872042, 0.0069965762452496565 },
    { 862625.7752930168, 307.15, 1171.5559626196055, 42.17967204126457, 169183.78791621458, 1465.773327796295, 1095.0387068260006, 0.006869228011026603 },
    { 886980.9836083521, 308.15, 1167.5031378714843, 43.4156032947623, 168181.9914702136, 1470.8840193486653, 1102.8229036544315, 0.00674233663392938 },
};

#define R134A_NTAB ((int)(sizeof(sat_table) / sizeof(sat_table[0])))

/* ---- out-of-table extrapolation constants (spec 5.2) ---------------- */
static const double R134A_RGAS_M = 8.314462618 / 0.102032;  /* R/M, J/(kg.K) */
static const double R134A_TC = 374.21;                      /* T_crit, K */
static const double R134A_WATSON_N = 0.38;                  /* Watson exp. */

/*
 * ---- solver-path range counters -------------------------------------
 * Counted once per fluidprops_sat() call (the solver's property entry
 * point), so r134a_props_diag.c calling r134a_tsat/hfg directly does NOT
 * inflate them.  Exposed read-only via r134a_props_range_stats().
 */
static long r134a_n_out_of_range = 0;
static long r134a_n_nonpos = 0;
static double r134a_p_seen_min = 1.0e300;
static double r134a_p_seen_max = -1.0e300;

void r134a_props_range_stats(long *n_out_of_range, long *n_nonpos,
                             real *p_min_seen, real *p_max_seen)
{
    if (n_out_of_range) *n_out_of_range = r134a_n_out_of_range;
    if (n_nonpos) *n_nonpos = r134a_n_nonpos;
    /* 0.0 = "no positive pressure seen yet" (sentinel guard). */
    if (p_min_seen)
        *p_min_seen = (r134a_p_seen_min < 0.5e300)
                          ? (real)r134a_p_seen_min
                          : (real)0.0;
    if (p_max_seen)
        *p_max_seen = (r134a_p_seen_max > -0.5e300)
                          ? (real)r134a_p_seen_max
                          : (real)0.0;
}

/*
 * Binary search: returns lo with sat_table[lo].p_sat <= p <
 * sat_table[lo+1].p_sat, or -1 when p is outside [p_min, p_max).
 */
static int r134a_sat_lo(double p)
{
    int lo = 0, hi = R134A_NTAB - 1, mid;

    if (p < sat_table[0].p_sat || p >= sat_table[R134A_NTAB - 1].p_sat)
        return -1;

    while (hi - lo > 1)
    {
        mid = (lo + hi) / 2;
        if (sat_table[mid].p_sat <= p)
            lo = mid;
        else
            hi = mid;
    }
    return lo;
}

/* Nearest table end used as the extrapolation anchor. */
static const SatProps *r134a_anchor(double p)
{
    return (p < sat_table[0].p_sat)
               ? &sat_table[0]
               : &sat_table[R134A_NTAB - 1];
}

real r134a_tsat(real p_abs)
{
    double p = (double)p_abs;
    int lo;

    if (p <= 0.0)
        return (real)sat_table[0].T_sat;  /* non-positive: anchor, counted by caller */

    lo = r134a_sat_lo(p);
    if (lo >= 0)
    {
        double p_lo = sat_table[lo].p_sat;
        double p_hi = sat_table[lo + 1].p_sat;
        double w = (p_hi > p_lo) ? (p - p_lo) / (p_hi - p_lo) : 0.0;

        return (real)(sat_table[lo].T_sat +
                      w * (sat_table[lo + 1].T_sat - sat_table[lo].T_sat));
    }

    {
        /*
         * Clausius-Clapeyron, ideal-gas vapor:
         * 1/T(p) = 1/T_a - (R/M) ln(p/p_a) / h_fg_a
         */
        const SatProps *a = r134a_anchor(p);

        return (real)(1.0 / (1.0 / (double)a->T_sat -
                             R134A_RGAS_M * log(p / (double)a->p_sat) /
                                 (double)a->h_fg));
    }
}

real r134a_hfg(real p_abs)
{
    double p = (double)p_abs;
    int lo;

    if (p <= 0.0)
        return (real)sat_table[0].h_fg;

    lo = r134a_sat_lo(p);
    if (lo >= 0)
    {
        double p_lo = sat_table[lo].p_sat;
        double p_hi = sat_table[lo + 1].p_sat;
        double w = (p_hi > p_lo) ? (p - p_lo) / (p_hi - p_lo) : 0.0;

        return (real)(sat_table[lo].h_fg +
                      w * (sat_table[lo + 1].h_fg - sat_table[lo].h_fg));
    }

    {
        /*
         * Watson correlation anchored at the table end:
         * h_fg = h_fg_a * [(1 - T/Tc) / (1 - T_a/Tc)]^0.38
         */
        const SatProps *a = r134a_anchor(p);
        double t = (double)r134a_tsat(p_abs);
        double t_a = (double)a->T_sat;

        return (real)((double)a->h_fg *
                      pow((1.0 - t / R134A_TC) /
                              (1.0 - t_a / R134A_TC),
                          R134A_WATSON_N));
    }
}

void fluidprops_sat(real p_abs, SatProps *sp)
{
    /*
     * Range counters live HERE (not in r134a_tsat/hfg): one refresh per
     * solver call, immune to direct diagnostic calls.
     */
    if (p_abs <= 0.0)
    {
        r134a_n_nonpos++;
    }
    else
    {
        if ((double)p_abs < r134a_p_seen_min)
            r134a_p_seen_min = (double)p_abs;
        if ((double)p_abs > r134a_p_seen_max)
            r134a_p_seen_max = (double)p_abs;
        if (p_abs < sat_table[0].p_sat || p_abs > sat_table[R134A_NTAB - 1].p_sat)
            r134a_n_out_of_range++;
    }

    sp->p_sat = p_abs;
    sp->T_sat = r134a_tsat(p_abs);
    sp->h_fg  = r134a_hfg(p_abs);

    /* Everything else: the rated 480 kPa constants, untouched by design. */
    sp->rho_l = R134A_CONST_RHO_L;
    sp->rho_v = R134A_CONST_RHO_V;
    sp->cp_l  = R134A_CONST_CP_L;
    sp->cp_v  = R134A_CONST_CP_V;
    sp->sigma = R134A_CONST_SIGMA;
}
