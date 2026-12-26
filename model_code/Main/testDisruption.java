// Extracted verbatim from SCF_RSim_v2_final.alp (AnyLogic 8.9.8)
// Agent: Main | Element: Event testDisruption -> Action

// ===== C1 流动性冲击强度扫描（纯金融，无物理中断） =====
financialShockMultiplier = shockMultiplierValue;
shockEndTime = time() + 90;

traceln("C1 冲击触发 @t=" + time()
        + " | multiplier=" + financialShockMultiplier
        + " | endTime=" + shockEndTime);
