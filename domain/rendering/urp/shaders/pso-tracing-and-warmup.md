---
title: "PSOトレースとGraphicsStateCollectionのウォームアップ"
type: explanation
status: reviewed
unity_versions:
  - "6000.3"
render_pipelines:
  - urp
source_checked: 2026-11-06
sources:
  - "https://unity3d.jp/game/introduction-to-urp-advanced-creators-unity-6-jp/"
  - "https://docs.unity.com/en-us/engine/6000.3/manual/materials-and-shaders/shaders/shader-troubleshooting/shader-reduce-stalling/shader-prevent-stutter/shader-pso-trace-warming/shader-pso-introduction"
  - "https://docs.unity.com/en-us/engine/6000.3/manual/materials-and-shaders/shaders/shader-troubleshooting/shader-reduce-stalling/shader-prevent-stutter/shader-pso-trace-warming/shader-pso-example"
  - "https://docs.unity.com/en-us/engine/6000.3/manual/materials-and-shaders/shaders/shader-troubleshooting/shader-reduce-stalling/shader-prevent-stutter/shader-pso-trace-warming/shader-pso-trace"
tested_editor_versions: []
---

# PSOトレースとGraphicsStateCollectionのウォームアップ

> 原典: Unity Technologies『上級 Unity クリエイター向け URP 入門 — Unity 6 版』（2024年）、PDF p.159–162。Unity 6000.3 公式文書を2026-11-06に照合。書籍の実験値・画面名は発行時点のもの。

## 結論・適用条件

Shader Variantの初回使用時にはShaderコンパイルとGraphics Pipeline State Object（PSO）作成によりスタッターが生じ得る。**Development Buildで実際に使用するGraphics Stateをトレースし、通常のPlayer実行時にはロード中などに事前準備する**のが基本方針。

Unity 6000.3公式では**GraphicsStateCollectionはExperimental APIであり、変更・削除され得る**と記載されている。長期運用を前提とした固定APIと見なさない。

## 仕組み

1. ターゲットPlatform/Graphics APIの**Development Build**で実際に発生したPSOをトレースし、GraphicsStateCollectionとして保存。Unity 6000.3の公式資料では、PSOトレースはDevelopment Buildのみ対応し、Release Buildでは利用できない。
2. 使用するSceneとQualityに対応するコレクションを用意。別GPU API、異なるQualityやShader Variantを混ぜて完全網羅と考えない。
3. 起動/Loading中にWarmUp、またはWarmUpProgressivelyで分割して事前作成。
4. PSO準備はCPU/GPU・メモリ・Buildサイズにコストがある。現場に現れないVariantまで過剰に含めない。

## 2024年eBookとの差分

- eBook p.162はPSOの主要対象をMetal / Vulkan / D3D12と説明。
- Unity 6000.3公式ではD3D11、OpenGL、OpenGLES、WebGLもAPI利用対象として記載し、これらは**従来のShader Warmupへフォールバック**する。すべてで同等のPSO生成になるわけではない。
- eBook p.161のAPI名・処理例は参照用。実装前に6000.3のAPIリファレンスとPackage構成で再確認する。

## 検証

Release PlayerでCold Start、Scene初回表示、Shader Variant切替のフレーム時間分布、ウォームアップ時間、メモリ、コレクション数、初回PSO生成の発生を比較。Driver Cacheの有無やOS更新で条件が変わるため、単発の2回目起動のみで改善判定しない。

## 関連

[カスタムシェーダー](custom-shaders.md) / [URP性能診断](../performance/urp-performance-profiling.md)

## 確認範囲

- Source: 上記eBook該当ページ、およびPropertiesに列挙したUnity公式マニュアルを参照。
- Static / Compile / Editor / Player / Device / Performance / Visual: **未実施**。この記事はUnity Editor・実機での動作保証ではない。
