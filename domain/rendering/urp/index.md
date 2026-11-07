---
title: "Unity 6 URP eBookドメイン知識ガイド"
type: reference
status: reviewed
render_pipelines:
  - urp
source_checked: 2026-11-06
sources:
  - "https://unity3d.jp/game/introduction-to-urp-advanced-creators-unity-6-jp/"
  - "https://docs.unity.com/en-us/engine/6000.3/manual/render-pipelines/universal-render-pipeline/customizing-urp/render-graph"
tested_editor_versions: []
---

# Unity 6 URP eBook ドメイン知識ガイド

原典はUnity Technologies（2024）『上級 Unity クリエイター向けユニバーサルレンダーパイプライン（URP）入門 — Unity 6版』。アップロードされた189ページのPDFの目次と関連セクションを参照し、**公式eBookと参照時点のUnity公式資料**を基に知識を整理した。PDFそのものはリポジトリへ複製しない。

## ジャンル別構成

- `core/`：URP Asset・Quality・レンダリング経路
- `lighting/`：ライト・影・Light Probe・APV
- `shaders/`：HLSL Shader・PSOウォームアップ
- `pipeline/`：Render Graph・Renderer Feature
- `effects/`：Camera・Volume・Post-processing・VFX表現
- `performance/`：SRP Batcher・GPU Resident Drawer・描画性能診断

## 対象ノートと原典の位置

| eBook PDF頁 | 主題 | ノート |
| --- | --- | --- |
| 13–30 | URP Asset / Renderer Data / Built-in移行 / 品質 | [品質・初期設定](core/overview-and-quality.md) |
| 31–32, 168–170 | GPU Resident Drawer / GPU Occlusion | [GPU Resident Drawer](performance/gpu-resident-drawer.md) |
| 33–36, 185–187 | Forward / Forward+ / Deferred | [レンダリング経路](core/rendering-paths.md) |
| 36–57, 82–91 | ライト / 影 / Rendering Layers / SSAO / Decal | [ライティングと影](lighting/lighting-and-shadows.md) |
| 58–81 | Light Probes / APV / Reflection Probes | [Probeライティング](lighting/probe-lighting.md) |
| 93–104 | URP HLSL / Custom Shader / Shadow | [カスタムシェーダー](shaders/custom-shaders.md) |
| 105–121 | Pipeline Callback / Render Graph / Feature | [Render Graph](pipeline/render-graph.md)・[Renderer Feature](pipeline/renderer-features.md) |
| 122–137 | Volume / Camera Stacking / RenderRequest | [Post-processingとCamera](effects/post-processing-and-cameras.md) |
| 138–159 | Shader Graph / VFX Graph / 2D / STP / HDR | [ビジュアル機能](effects/visual-tools-and-upscaling.md) |
| 159–162 | GraphicsStateCollectionとPSO | [PSOトレース](shaders/pso-tracing-and-warmup.md) |
| 163–173, 185–187 | CPU/GPU Profiling / Optimization | [URP性能診断](performance/urp-performance-profiling.md) |
| 12, 170–171 | SRP Batcher | [SRP Batcher（URPでの利用）](performance/srp-batcher.md) |

## 他の公式eBookとの連携

2025年版『Unity 6 で生産性を高めるためのヒント』p.52–65にあるLighting・Decal・Post Effect等の一般的な説明は本ドメインの既存正本へ接続する。Shader・Material Variantの管理は[共通Shader Variant](../common/shader-and-material-variants.md)、Trim Sheetと制作バジェットは[Asset制作](../common/asset-budgets-and-trim-sheets.md)を新しい正本として扱う。

## 原典と現行仕様を混同しない

- 原典は**2024年のUnity 6版**であり、あらゆるReleaseに対する最新仕様書ではない。EditorのUI名・APIのExperimental状態・サポートGraphics APIの差分を確認する。
- eBook p.35の表に「Forward+」の列名重複があるため、数値・上限を引用するときは現行公式資料を優先する。参照したURP公式マニュアルにはeBookに記載のないDeferred+も含まれる。
- SRP BatcherはDraw Call削減というより、**CPU側のRender State更新の抑制**を本質とする。
- eBook p.31のバッチ数3569→506は**特定のサンプル**。汎用的な改善率の根拠には使用しない。
- eBook p.162のPSO対象Graphics API記述は参照した公式マニュアルで説明されるフォールバック仕様を反映していない。その資料ではGraphicsStateCollectionがExperimental扱いになっている。
- eBook掲載のShader/Renderer Featureコードは「読解例」。UnityプロジェクトでのCompile/Device検証は**まだ行っていない**。

## 今回の範囲と未実施

- 全章の主題を案内するが、**189ページの全手順・全表・全サンプルを逐語的に再実装したものではない**。著作物をコピーせず実装に使える意思決定と診断方法に再構成。
- VFX Graph、2D Renderer、STP、HDR Displayの個別APIやPlatform互換性の完全調査は未着手。必要になったテーマから正本を分離して追加。
- Editorでの実装・Player Build・実機計測は未実施。技術記事のstatus: reviewedを測定完了と読み替えない。

## 維持方法

Version固有の変更が公式Release Notesで確定した場合のみdomain/version/<release-line>/に差分を作る。一般的な仕組みはこのdomain/rendering/urp/に維持し、他分野へ本文を複製しない。

> **Versionの扱い**：URLに記録されたUnityマニュアルの版は出典の追跡用であり、このURP知識全体をそのVersionに限定しない。特定のAPI・描画経路・Package対応は利用環境に応じて再確認する。
