---
title: "Shader・Renderingレビュー（UnityAgent移植案）"
type: standard
status: draft
source_checked: 2026-11-05
sources:
  - https://github.com/DarumaPPAP/UnityAgent/blob/eb055f1df06dfeafecdc1e1538e3bf8b1ec397bd/src/unityagent/policy/user/user-policy.yaml
---

# Shader・Renderingレビュー（移植案）

## 判断基準

条件分岐はstatic/dynamicの二択だけで判断しない。`compile-fixed`、`draw-uniform`、`spatially-coherent runtime`、`lane-divergent runtime`の違いと、必要なShader Variant数を比較する。

- draw-uniformなMaterial条件分岐では、不要なVariant増加を避ける選択肢を比較する。
- Static Variantが有利なケースでも、Variant増大・Compile/Build時間・実PlayerでのVariant可用性を確認する。
- `branchless`化、`clip`/`discard`、動的分岐は万能ではない。GPUのRegister Pressure、Overdraw、Bandwidth、Occupancy等に影響する可能性を対象環境で測る。
- 実測がない性能上の効果は推測として扱う。Shader/Render Pipelineの契約とUnity/Package Versionを必ず区別する。

## 適用境界

本書は**レビュー時の比較軸**であり、すべてのRendererやGPUに同じ最適化が有効という仕様ではない。特定Shaderの根拠付き説明・実測は`domain/rendering/`へ保存する。
