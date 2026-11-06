---
title: "プラットフォーム別フレーム・メモリ・熱予算"
type: explanation
status: reviewed
unity_versions:
  - "6000.3"
source_checked: 2026-11-06
sources:
  - "https://unity3d.jp/game/ultimate-guide-to-profiling-unity-games-unity-6/"
  - "https://docs.unity.com/en-us/engine/6000.3/manual/analysis/profiler/visualizing-data/highlights"
  - "https://docs.unity.com/en-us/engine/6000.3/manual/analysis/performance-memory"
tested_editor_versions: []
---

# プラットフォーム別フレーム・メモリ・熱予算

> 原典: Unity Technologies『Unity ゲームのプロファイリングに関する決定版ガイド（Unity 6版）』（2025年・添付PDF）、本文記載のページ。原典の例・推奨値は測定条件に依存する。Unity 6000.3の公式資料と確認日（2026-11-06）を区別して記録。

## 結論

性能Tierごとに**フレーム予算・メモリ予算・熱/電力の持続条件**を定義する。eBook p.35–44のモバイル例をSwitchやPCへ固定値として転用しない。

## eBookの予算例

- 30fpsの表示間隔は33.33ms、60fpsは16.67ms（p.9）。
- モバイル向けの例として**35%程度を余裕/アイドル時間**に確保する考えを説明（p.36）。`33.33ms × 0.65 = 21.67ms`、`16.67ms × 0.65 = 10.83ms`は**例示**であって全端末の推奨・保証値ではない。
- メモリ上限は物理RAM/VRAM容量をそのまま使用可能量と考えない。OS予約、共有メモリ、GPUドライバー、開発機と製品機の相違を確認（p.40–43）。
- 画像圧縮、Mipmap、RTサイズ、頂点属性、DRAMアクセスは性能と消費電力の両方に関わる（p.37）。

## 検証マトリクス

| 軸 | 記録 |
| --- | --- |
| ハード | 機種・Revision・Performance Tier・開発機/製品機 |
| Build | Unity/Package・CPU architecture・Graphics API |
| 負荷 | 30分程度など同一プレイ区間と冷間/温間、演出最大場面 |
| Frame | CPU Active / GPU / Frame Timeの中央値・Worst・長いフレーム比 |
| Memory | Resident/Committed/Managed/Native/Graphics（利用可能なもの） |
| 画質 | 解像度・HDR・Texture Format・LOD・AA等 |

## 携帯機向け注意

携帯機（例：Switch）はハードウェア・電力条件に合わせて**機種別に**検証し、モバイル向けの熱数式をそのまま流用しない。GPU/CPU時間の短縮が持続性能や電池持ちに直結したと断定せず、長時間実機測定で評価する。

## 関連

[Memory Profiler](profiler/memory-profiler.md) / [測定フロー](profiler/profiling-workflow.md)


## 検証状態

- Source: 添付eBookおよび上記公式ドキュメントを参照・照合。
- Unity Editor / Player / Device / Performance: **未実施**。実機効果・Profiler計測済みと解釈しない。
