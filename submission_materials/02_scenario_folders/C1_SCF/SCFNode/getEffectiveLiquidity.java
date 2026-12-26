// Extracted verbatim from SCF_RSim_v2_final.alp (AnyLogic 8.9.8)
// Agent: SCFNode | Element: Function getEffectiveLiquidity

Main main = (Main) getRootAgent();
return liquidityRatio * main.financialShockMultiplier;
