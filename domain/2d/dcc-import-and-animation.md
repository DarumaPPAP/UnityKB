---
title: "Aseprite・PSD Importer・Sprite Libraryのワークフロー"
type: explanation
status: reviewed
source_checked: 2026-11-08
sources:
  - "https://docs.unity3d.com/Packages/com.unity.2d.aseprite@6.0/manual/ImporterFeatures.html"
---

# Aseprite・PSD Importer・Sprite Libraryのワークフロー

## 原典の要点

- **Aseprite Importer**：.asepriteのSprite/Frame AnimationをUnityへ取り込む。AsepriteのTagをIdle/Walk等のAnimation区分に、Sliceを部位区分に使う（p.36–38）。
- **PSD Importer**：レイヤー構造を保持してPSD/PSBからSprite・Prefabを生成し、Photoshopの修正を再Importへ反映させる（p.38–39）。
- **2D Animation / IK**：ボーンとIKによって手足等の動きを調整する。固定された画像差分Animationと使い分ける（p.42）。
- **Sprite Library / Sprite Resolver**：CategoryとLabelを基にSpriteを参照し、武器や表情などの差し替えを管理する（p.48–50）。

## 制作チームの境界

Source DCCファイルを正本にするか、Unity内PrefabのOverrideを正本にするかを決めておく。再Import後にGUID、骨構造、AnimationClip名、Sprite Libraryの参照が維持されるか検査する。

## 失敗条件

DCCのTag/Slice名変更によるClip再生成、レイヤー改名・削除によるPrefab参照切れ、IKの実行コスト、画像の圧縮劣化。AsepriteのTilemap自動生成はImporter Packageによる機能であり、すべてのEditorやPackage構成にあると決めつけない。

原典：提供PDF p.36–39、42、48–51。
