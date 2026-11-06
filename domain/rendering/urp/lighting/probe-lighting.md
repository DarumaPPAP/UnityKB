---
title: "Light Probe・APV・Reflection Probeの選択"
type: explanation
status: reviewed
unity_versions:
  - "6000.3"
render_pipelines:
  - urp
source_checked: 2026-11-06
sources:
  - "https://unity3d.jp/game/introduction-to-urp-advanced-creators-unity-6-jp/"
  - "https://docs.unity.com/en-us/engine/6000.3/manual/lighting-overview/lighting/probevolumes/concept"
  - "https://docs.unity.com/en-us/engine/6000.3/manual/lighting-overview/lighting/probevolumes/streaming"
  - "https://docs.unity.com/en-us/engine/6000.3/manual/lighting-overview/lighting/probevolumes/probe-volumes-change-lighting-at-runtime/bakedifferentlightingsetups"
  - "https://docs.unity.com/en-us/engine/6000.3/manual/lighting-overview/lighting/probevolumes/fixissues/troubleshoot-light-leaks"
tested_editor_versions: []
---

# Light Probe・APV・Reflection Probeの選択

> 原典: Unity Technologies『上級 Unity クリエイター向け URP 入門 — Unity 6 版』（2024年）、PDF p.58–81。Unity 6000.3 公式文書を2026-11-06に照合。書籍の実験値・画面名は発行時点のもの。

## 結論

静的シーンの間接光を動的オブジェクトへ適用する方法としてLight Probe GroupとAdaptive Probe Volumes（APV）を比較する。**自動配置・ピクセルごとの補間・ストリーミング・シナリオ切替**がAPVの価値だが、Bakeデータ・GPUメモリ・アセット配送が増える可能性がある。

| 機能 | Light Probe Group | APV |
| --- | --- | --- |
| 配置 | 手動中心 | ジオメトリ密度に応じた自動配置 |
| 動的オブジェクトへのサンプリング | 主にオブジェクト単位 | ピクセル単位の照明評価が可能 |
| データのストリーミング | 標準のAPV機構なし | Disk / CPU→GPUなどを設定可能 |
| 複数ライティング条件 | 別途構成が必要 | Lighting Scenariosの切替・ブレンド |
| 採用コスト | シンプルなシーンで低め | Bake・メモリ・Streaming・Leak調整が必要 |

## APVのワークフロー

1. URP AssetでLight Probe Lighting方式を確認し、必要なSceneにAPVを配置する。
2. Baking SetとProbe密度を設計し、Bake結果をRendering DebuggerのProbe Volumes表示で検証する。
3. 壁裏の光が漏れる場合、まず壁の厚み・Probe配置・Rendering Layersを確認。必要に応じてBias、Dilation、Probe Adjustment Volumeを調整して再Bakeする。
4. 大規模シーンではStreamingを検討。Unity 6000.3では**APVのStreamingとAssetBundles/Addressablesによるロードは同時に併用しない**旨が公式に記載されている。
5. Lighting Scenariosをブレンドするなら、各BakeでProbe位置・個数を一致させる必要がある。直射光・ライトの有効状態は別途制御する。

## 間違えやすい点

- APVは「動的GIを無償で実行する仕組み」ではなく、主にベイク済み間接光を利用するためのデータ構造とサンプリング方式。
- Streamingがあってもディスク・CPU・GPU間の転送と常駐メモリの評価が必要。
- Probe Adjustment Volumeを大量に使うとBake時間と保守負担が増える可能性がある。
- Reflection Probeは主に反射環境を提供する別機能。Cube Mapの解像度とBlend / Box Projectionを個別に判断する。

## 検証

同一カメラ位置と照明条件で、Probe間の継ぎ目、リーク、Bake時間、Build/Addressablesサイズ、CPU/GPUメモリ、Streaming時のスパイクを比較する。

## 関連

[ライティングと影](lighting-and-shadows.md) / [GPU Resident Drawer](../performance/gpu-resident-drawer.md)

## 確認範囲

- Source: 上記eBook該当ページ、およびPropertiesに列挙したUnity公式マニュアルを参照。
- Static / Compile / Editor / Player / Device / Performance / Visual: **未実施**。この記事はUnity Editor・実機での動作保証ではない。
