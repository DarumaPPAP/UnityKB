---
title: "Profile Analyzerでの複数フレーム比較"
type: howto
status: reviewed
unity_versions:
  - "6000.3"
source_checked: 2026-11-06
sources:
  - "https://unity3d.jp/game/ultimate-guide-to-profiling-unity-games-unity-6/"
  - "https://docs.unity.com/en-us/engine/6000.3/manual/packages-list/feature-sets/developer-tools-feature"
  - "https://docs.unity.com/en-us/engine/6000.3/manual/packages-list/packages-all/pack-safe/com-unity-performance-profile-analyzer"
tested_editor_versions: []
---

# Profile Analyzerでの複数フレーム比較

> 原典: Unity Technologies『Unity ゲームのプロファイリングに関する決定版ガイド（Unity 6版）』（2025年・添付PDF）、本文記載のページ。原典とUnity 6000.3公式資料を2026-11-06に照合。Unity Player・ターゲット実機での検証は別途必要。

## 結論

単一フレームの偶発的な差ではなく、**同一条件の複数フレームで統計分布とマーカー構成を比較**する。Profile AnalyzerはProfilerのCPUマーカーデータを複数フレームにわたって集計し、二つのデータセットをCompareできる（eBook p.52–58）。

## Single / Compareの使い方

| ビュー | 用途 |
| --- | --- |
| Single | 一つのCaptureでFrame、Thread、Markerの最小/最大/中央値/平均/分位を調査 |
| Compare | Before/Afterの二つのCaptureを読み、Markerの時間やばらつきを比較 |
| 同一Captureの分割比較 | 典型的フレーム群と長いフレーム群を比較し、Spike特有のMarkerを抽出 |

## 比較プロトコル

1. Build、Platform、Scene、Camera、Quality、再生操作、ウォームアップ、Capture区間を固定。
2. Profiler Captureを保存し、同じ手順でBefore/After各複数セットを収録する。
3. Frame Timeの中央値だけでなく最長フレームとばらつきを比較。対象MarkerのTotal/Mean/Medianも確認。
4. Marker名・Shader Variant・Thread構成が変わっている場合は、単純なMarker差分を同一処理の高速化と断定しない。
5. 独立したGPUボトルネックはGPU Profilerの測定結果も合わせる。CPUマーカー統計だけではGPU改善を証明できない。

## eBookの操作上の注意

- p.56ではProfiler Capture `.data` とProfile Analyzer用 `.pdata` の形式の区別を説明。ファイル形式とUIはPackage Versionで確認する。
- p.57–58は中央値と最長フレーム等を比較し、外れ値の原因を探す手法を紹介。
- 300 Frame等は**一例**であり統計的に十分な長さを保証するものではない。測定対象の再現性に応じて増やす。

## 関連

[計測ワークフロー](profiling-workflow.md) / [フレーム予算](frame-budget-and-bottleneck.md)


## 検証状態

- Source: 添付eBookおよび上記公式ドキュメントを参照・照合。
- Unity Editor / Player / Device / Performance: **未実施**。実機効果・Profiler計測済みと解釈しない。
