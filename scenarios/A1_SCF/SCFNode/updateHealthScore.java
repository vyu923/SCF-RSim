// Extracted verbatim from SCF_RSim_v2_final.alp (AnyLogic 8.9.8)
// Agent: SCFNode | Element: Function updateHealthScore

double op = orderFulfillmentRate;
double fin = (liquidityRatio - 0.3) / 0.5;
double rel = Math.min(1.0, degree() / 40.0);
healthScore = 0.4 * op + 0.35 * fin + 0.25 * rel;
