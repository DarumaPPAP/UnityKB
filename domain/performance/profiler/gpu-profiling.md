---
title: "GPU律速と描画負荷のプロファイリング"
type: howto
status: reviewed
unity_versions:
  - "6000.3"
source_checked: 2026-11-06
sources:
  - "https://unity3d.jp/game/ultimate-guide-to-profiling-unity-games-unity-6/"
  - "https://docs.unity.com/en-us/engine/6000.3/manual/analysis/profiler/visualizing-data/modules-introduction"
  - "https://docs.unity.com/en-us/engine/6000.3/manual/analysis/graphics-performance-profiling/profile-rendering/frame-debugger/frame-debugger"
tested_editor_versions: []
---

# GPU律速と描画負荷のプロファイリング

> 原典: Unity Technologies『Unity ゲームのプロファイリングに関する決定版ガイド（Unity 6版）』（2025年・添付PDF）、本文記載のページ。原典の例・推奨値は測定条件に依存する。Unity 6000.3の公式資料と確認日（2026-11-06）を区別して記録。

## 結論

GPU時間の主因を**Pass、Pixel/Overdraw、Shader ALU/Texture、帯域幅、Shadow/Post-processing、ジオメトリ**のどこにあるかまで切り分ける。Unity ProfilerのGPU Usageは環境・オーバーヘッドの制約があるため、実機のネイティブGPU解析と相互確認する。eBook p.33–35, 70–77。

## 症状別の仮説

| 観測 | 疑う要因 | 切り分け方 |
| --- | --- | --- |
| 透過Particleが多い | Overdraw、Pixel/Blend、Bandwidth | 表示面積・重なり・解像度を単独で変える |
| PostProcessが長い | Fullscreen Pass・RT読み書き | Volume/Renderer Feature単位でOFF/ON |
| Shadow Passが長い | Light/ShadowCaster/Atlas | Cast/Resolution/Cascadeの差分 |
| 高解像度で大きく悪化 | Pixel/Fillrate/Bandwidth | Resolution/Render Scale比較 |
| Meshが細かい | 小三角形・Vertex/Index・LOD | TrianglesやLOD距離を変える |
| Texture関連で悪化 | 非圧縮・高解像度・Mipなし・帯域幅 | 圧縮形式・Mipmap・Cache Metrics |

## 推奨診断の順

1. ターゲットAPIのGPUツールで実測し、CPU律速と混同していないか確認する。
2. Frame Debugger / URP Render Graph ViewerでPassとDraw構造を把握。**Frame Debuggerは主にイベント構造のデバッガーでありGPU実行時間の代用ではない**。
3. GPUキャプチャでPass時間、波占有率、Register Pressure、Bandwidth、Texture Fetch、Overdrawを確認できる場合はそれぞれ比較。
4. 解像度・表示面積・Shader/Texture/LOD・Shadow/Postのうち1条件だけ変えて因果を検証。
5. CPU Render Thread・GPU Frame Time・VRAM/RT・Visualへの波及を併記。

## 原典の注意

eBook p.34–35はモバイルのVulkanキャプチャやFloat精度、分岐、レジスタ、微小三角形などを候補として列挙する。**どれが実際の律速かはGPU Architecture・Shader・画面構成に依存**し、精度を一律halfに変えるなどの推奨ではない。

## 関連

[描画デバッグツール](render-debugging-tools.md) / [URP固有の診断](../../rendering/urp/performance/urp-performance-profiling.md)


## 検証状態

- Source: 添付eBookおよび上記公式ドキュメントを参照・照合。
- Unity Editor / Player / Device / Performance: **未実施**。実機効果・Profiler計測済みと解釈しない。
