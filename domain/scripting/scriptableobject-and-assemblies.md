---
title: "ScriptableObject・asmdef・条件付きコンパイル"
type: explanation
status: reviewed
source_checked: 2026-11-08
sources:
  - "https://docs.unity3d.com/Manual/intro-to-scripting.html"
---

# ScriptableObject・asmdef・条件付きコンパイル

## ScriptableObjectの責務

原典p.83–86では、ユニット名・Avatar・HPなどの共有データをScriptableObject Assetに置く例を紹介する。複数Prefab Instanceが**同じAsset参照を共有**できるため、コピーを増やさずデータ更新・調整を行える。

- **向く用途**：共通設定、初期値、ゲームデザイナーが編集するマスターデータ。
- **向かない用途**：ユーザーSaveデータの永続化先、Sceneごとの可変状態を自動的に安全に分離する用途。
- ScriptableObjectには実行時のMutable状態を持てるため、「副作用が発生しない」ことは保証されない。Editor PlayでAssetを変更するコードの扱いも決めておく。
- 原典の「JSON/XMLよりGCが発生しない・速い」は測定条件のない一般的な性能保証ではない。Assetロード、参照、シリアライズ方式、サイズを揃えて比較する。

## Assembly Definition

原典p.86–87のasmdefは、コードを責務別Assemblyに分けて依存関係を明示し、不要な再Compile対象を減らすための仕組み。分割しすぎると参照管理・循環依存・Testコードの準備が増える。

Editor専用コードはEditor向けAssemblyに限定し、UnityEditor名前空間がPlayerビルドへ混入しないようにする。Editorフォルダーだけに依存せず、asmdefの対象Platformと参照関係を確認する。

## Scripting Defines

原典p.82–83はPlatform・Backendで異なるコードを条件付きCompileする方法を紹介。DefineはPlayer SettingsとBuild Profileの両方に関係する。**同じSourceでもBuild ProfileのDefinesが異なれば別コード**になるため、テスト・CI側にも実際のDefine集合を保存する。

原典：提供PDF p.82–87。Compile・Editor未検証。
