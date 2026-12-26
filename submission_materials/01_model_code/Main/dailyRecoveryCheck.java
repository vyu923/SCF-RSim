// Extracted verbatim from SCF_RSim_v2_final.alp (AnyLogic 8.9.8)
// Agent: Main | Element: Event dailyRecoveryCheck -> Action

if (financialShockMultiplier != 1.0 && time() >= shockEndTime) {
    financialShockMultiplier = 1.0;
    traceln("C1 金融传染恢复：全局乘数恢复为1.0，时间：" + time());
}
