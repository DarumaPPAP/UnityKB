---
title: "URPカスタムシェーダーの移植と実装"
type: explanation
status: reviewed
unity_versions:
  - "6000.3"
render_pipelines:
  - urp
source_checked: 2026-11-06
sources:
  - "https://unity3d.jp/game/introduction-to-urp-advanced-creators-unity-6-jp/"
  - "https://docs.unity.com/en-us/engine/6000.3/manual/materials-and-shaders/shaders/writing-custom-shaders-urp"
  - "https://docs.unity.com/en-us/engine/6000.3/manual/materials-and-shaders/shaders/writing-custom-shaders-urp/use-built-in-shader-methods/import"
tested_editor_versions: []
---

# URPカスタムシェーダーの移植と実装

> 原典: Unity Technologies『上級 Unity クリエイター向け URP 入門 — Unity 6 版』（2024年）、PDF p.21, 93–104。Unity 6000.3 公式文書を2026-11-06に照合。書籍の実験値・画面名は発行時点のもの。

## 結論

Built-inのSurface Shaderや古いCGインクルードをURPへそのまま移植できるとは限らない。**ShaderLabのSubShader/Pass構造は共通でも、HLSL Library・LightMode・Light/Shadow API・Keywordが異なる**。

## 公式の基本事項

- URP用SubShaderではRenderPipeline=UniversalPipelineのタグを使用する。
- HLSLPROGRAM / ENDHLSL内でURPのShaderLibrary/Core.hlslを参照できる。Lighting.hlslはライト計算等に使用する。
- 典型的なUnlit ShaderではTransformObjectToHClipを用いてオブジェクト座標からクリップ座標へ変換する。
- マテリアル固有値はUnityPerMaterial CBUFFERへ整理してSRP Batcherへの適合を確認する。複数Pass間もレイアウトを揃える必要がある。

## 移植時チェック項目

1. RenderPipelineタグと対象LightMode（例：UniversalForward、ShadowCaster、DepthOnly等）が実際の描画経路と一致しているか。
2. 使用している入力（Position/Normal/UV）とTransform、ShadowCoord、Lighting関数の依存Includeが正しいか。
3. Material PropertyとCBUFFER、Keyword宣言とStrip設定が一致しているか。
4. Main Light/Additional Light/Shadow/FOG/Rendering Layer等の**使用する組み合わせだけ**をビルド対象に残しているか。
5. Frame Debuggerの描画パスと実機画質が一致するか。

## トレードオフ

- Shader Graphは表現の探索・試作に向くが、生成コード・Variant・サンプラ・GPU命令数を評価する。
- HLSLは制御性が高いが、Lighting/ShaderLibraryの変更に追随する保守コストが生じる。
- 単にhalfを増やす、動的分岐に変える、といった一般論だけで最適化を採用しない。

## 検証

Material/Shader InspectorのSRP Batcher compatibility、PlayerビルドのVariantログ、Frame Debugger、GPUプロファイラによるALU/Texture/帯域幅を確認。eBook掲載のShadow pragmaは**2024年時点の例**なので現行Packageのコード・公式Shader例に合わせて再確認する。

## 関連

[SRP Batcher](../performance/srp-batcher.md) / [レンダリングパス](../core/rendering-paths.md)

## 確認範囲

- Source: 上記eBook該当ページ、およびPropertiesに列挙したUnity公式マニュアルを参照。
- Static / Compile / Editor / Player / Device / Performance / Visual: **未実施**。この記事はUnity Editor・実機での動作保証ではない。
