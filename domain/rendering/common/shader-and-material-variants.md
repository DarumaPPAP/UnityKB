---
title: "Shader VariantとMaterial Variantの運用"
type: explanation
status: reviewed
source_checked: 2026-11-08
sources:
  []
---

# Shader VariantとMaterial Variantの運用

## Shader Variant（原典p.58）

原典はビルド時間・サイズ対策としてshader_featureとmulti_compileを使い分けることを紹介する。ただし、**shader_featureへ置き換えれば常に安全という意味ではない**。ビルド時のMaterial参照・Runtime Keyword変更・ShaderVariantCollectionの収録・Strip設定により、必要Variantが削除される場合がある。

## Material Variant（p.59）

Material Variantは共通Materialから派生させ、相違するPropertyだけをOverrideできる。Base Materialの更新をまとめて伝播させるためのAuthoring機能であり、Variantを使うだけでDraw/SetPassが減る保証はない。

## 実務の判断と検証

1. KeywordがMaterialの静的組合せだけに依存するか、Runtimeで切り替わるかを分類。
2. Variant数、Shader Build時間、Build Size、Runtime Missing Variantを計測。Strict MatchingやPlatform依存のStrip条件を確認する。
3. Material Variantの継承階層を深くしすぎず、OverrideとBase変更の影響範囲を可視化する。
4. 実機でShader Miss、Fallback、SetPass、画質を確認。Editorでの表示成功だけで採用しない。

関連：[URP Shader](../urp/shaders/custom-shaders.md)、[PSO Warmup](../urp/shaders/pso-tracing-and-warmup.md)、[URP性能計測](../urp/performance/urp-performance-profiling.md)。

原典：提供PDF p.58–59。Build・実機未検証。
