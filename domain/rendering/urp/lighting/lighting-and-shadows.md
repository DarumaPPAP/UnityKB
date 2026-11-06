---
title: "URPのライティング・シャドウ・レンダリングレイヤー"
type: explanation
status: reviewed
unity_versions:
  - "6000.3"
render_pipelines:
  - urp
source_checked: 2026-11-06
sources:
  - "https://unity3d.jp/game/introduction-to-urp-advanced-creators-unity-6-jp/"
  - "https://docs.unity.com/en-us/engine/6000.3/manual/lighting-overview/shadows/shadow-realtime/shadow-cascades/use"
  - "https://docs.unity.com/en-us/engine/6000.3/manual/render-pipelines/universal-render-pipeline/urp-reference/universalrp-asset"
tested_editor_versions: []
---

# URPのライティング・シャドウ・レンダリングレイヤー

> 原典: Unity Technologies『上級 Unity クリエイター向け URP 入門 — Unity 6 版』（2024年）、PDF p.36–57, 82–91。Unity 6000.3 公式文書を2026-11-06に照合。書籍の実験値・画面名は発行時点のもの。

## 結論

リアルタイムの影は**シャドウキャスター数、投影距離、Cascade数、Atlas解像度、フィルタリング、ライト種別**で支配的に変わる。まず見せたい距離を確定し、Atlas解像度を上げる前にMax Distanceを詰める。

## 仕組み

- メインDirectional Lightの影はライトから見た深度をShadow Mapへ描画する。Max Distanceを過大にすると近景の有効テクセル密度が下がる。
- Cascadesは視点近くへシャドウ解像度を配分するが、キャスターの描画・管理コストが増え得る。
- Additional LightsのShadow Atlasは複数ライトで共有する。Point Lightは一般に6方向の投影を必要とし、Spot Lightより影のコストが大きくなりやすい。
- Light Layers / Rendering Layersは、どのレンダラーにライトを適用するかを分離する機能。一般的なGameObject Layerとは目的が異なる。
- Baked/Mixed/Realtimeは静的・動的オブジェクトの要件と間接光品質で選ぶ。リアルタイムのSpecularが必要なら単純に全ベイクへ置き換えない。

## 診断・調整順序

1. Main Light / Additional Lights / ShadowAtlasを分け、Frame Debuggerで各Shadow Passを確認。
2. Shadow Distanceを視認可能な距離に縮める。変更前後の接地感を比較。
3. Cascade CountとSplitを変更し、キャスターDraw数と近景の解像感を同時に見る。
4. Additional Lightsは必要なライトだけ影を許可し、可能ならLight Cookieなどの表現代替を比較。
5. SSAOやDecalはRenderer Featureによる追加のDepth/Normal依存・RT/Passを確認する。

## 注意

- 高解像度Shadow Mapが常に良いわけではない。Soft Shadowsは視覚品質とGPUコスト双方に影響する。
- SSAOは幾何の接触感を補助する画面空間の近似で、ベイクGIの代替ではない。
- Decal Projectorは投影のため追加の描画・深度処理が必要になり得る。Renderer Featureの有無を確認。
- 2024年eBookのUI名・ライト数はUnity 6000.3で変更されている可能性がある。現行Assetで再確認する。

## 検証

一つずつ変更してGPUのShadow時間・Render Thread・SetPass/Draw Calls・Shadow Atlas使用量・Visualを記録。カメラ距離とライト配置は固定する。

## 関連

[Probeライティング](probe-lighting.md) / [URP性能診断](../performance/urp-performance-profiling.md)

## 確認範囲

- Source: 上記eBook該当ページ、およびPropertiesに列挙したUnity公式マニュアルを参照。
- Static / Compile / Editor / Player / Device / Performance / Visual: **未実施**。この記事はUnity Editor・実機での動作保証ではない。
