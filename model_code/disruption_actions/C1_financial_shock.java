// C1 | systemic financial shock, M = 0.6 for 90 days
// Reconstructed from the version used to produce the archived dataset.
// Consistency with the archived data is checkable: disrupted-node count and
// trigger day are verified by the validation scripts in src/.
// Paste into: Main -> Event testDisruption -> Action
// 纯金融传染：全局乘数 0.6，持续 90 天；无物理中断
financialShockMultiplier = 0.6;
shockEndTime = time() + 90;
traceln("C1 金融传染触发：乘数=0.6，结束时间=" + shockEndTime);
