---
title: "URPアセット・レンダラーデータ・品質設定"
type: explanation
status: reviewed
unity_versions:
  - "6000.3"
render_pipelines:
  - urp
source_checked: 2026-11-06
sources:
  - "https://unity3d.jp/game/introduction-to-urp-advanced-creators-unity-6-jp/"
  - "https://docs.unity.com/en-us/engine/6000.3/manual/render-pipelines/universal-render-pipeline/urp-reference/universalrp-asset"
tested_editor_versions: []
---

# URPアセット・レンダラーデータ・品質設定

> 原典: Unity Technologies『上級 Unity クリエイター向け URP 入門 — Unity 6 版』（2024年）、PDF p.13–30。Unity 6000.3 公式文書を2026-11-06に照合。書籍の実験値・画面名は発行時点のもの。

## 結論・適用条件

URPの設定は、**パイプラインアセット（品質・影・ライト・テクスチャ）**、**Universal Renderer Data（描画パス・Renderer Feature）**、**Camera / Quality設定**を分けて追う。GPU・CPU負荷は各設定の組合せで変わるため、単一の「推奨プリセット」を全機種へ流用しない。

## 仕組みと設定の責務

| 対象 | 代表的な責務 | 間違えやすい点 |
| --- | --- | --- |
| URP Asset | Render Scale、Depth/Opaque Texture、影、HDR、SRP Batcher、ライト設定 | 品質別に異なるAssetを割り当てられる |
| Universal Renderer Data | Forward/Forward+/Deferred、Renderer Feature、レイヤー、深度プリパスの扱い | URP Asset内のRenderer Listから参照される別アセット |
| Quality Settings | Quality Level とRender Pipeline Assetの選択 | Graphicsのデフォルト設定だけ見ても実際の品質を確定できない |
| Camera | HDR、Post-processing、Depth/Opaque Texture等のオーバーライド | Camera Stackingで追加の描画負荷が発生し得る |

## 初期設定・移行

1. 既存Built-inプロジェクトの変換はGitで変更前を記録。マテリアル変換・Animation Clip変換・Render Settings変換を分けて実施する。
2. カスタムシェーダーはMaterial Upgradeだけでは自動変換されない。URP用HLSLまたはShader Graphへ対応する。
3. 品質レベルごとにURP AssetとRenderer Dataを対応づけ、同じシーン・同じカメラ軌道で比較する。
4. Depth Texture / Opaque Textureは必要な表現・Renderer Featureが要求する場合だけ有効にする。無効化が常に高速とは限らない。

## 主要なトレードオフ

- Render Scaleを下げると描画ピクセル数は減るが、アップスケール後の画質が落ちる可能性がある。
- HDRと高精度Color Formatは表現幅と引き換えにRTメモリ・帯域幅が増える可能性がある。
- QualityごとにAssetを分けると検証が容易になるが、設定ドリフトに注意する。
- SRP Batcherは描画準備のCPUコスト低減であり、Draw Call自体の削減と同義ではない。詳細は[SRP Batcher](../performance/srp-batcher.md)。

## 検証手順

品質レベル、Graphics API、プラットフォーム、解像度、Camera数を記録。ProfilerでMain/Render Thread、GPU、Rendering統計、RTメモリを比較し、Frame DebuggerとRender Graph Viewerで追加パスを確認する。

## 関連

[レンダリングパス](rendering-paths.md) / [Render Graph](../pipeline/render-graph.md) / [URP性能診断](../performance/urp-performance-profiling.md)

## 確認範囲

- Source: 上記eBook該当ページ、およびPropertiesに列挙したUnity公式マニュアルを参照。
- Static / Compile / Editor / Player / Device / Performance / Visual: **未実施**。この記事はUnity Editor・実機での動作保証ではない。
