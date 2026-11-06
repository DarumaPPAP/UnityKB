---
title: "URPのForward・Forward+・Deferred・Deferred+選択"
type: explanation
status: reviewed
unity_versions:
  - "6000.3"
render_pipelines:
  - urp
source_checked: 2026-11-06
sources:
  - "https://unity3d.jp/game/introduction-to-urp-advanced-creators-unity-6-jp/"
  - "https://docs.unity.com/en-us/engine/6000.3/manual/render-pipelines/universal-render-pipeline/introduction/urp-concepts/rendering-paths/forward-rendering-paths"
  - "https://docs.unity.com/en-us/engine/6000.3/manual/render-pipelines/universal-render-pipeline/introduction/urp-concepts/rendering-paths/introduction-urp"
  - "https://docs.unity.com/en-us/engine/6000.3/manual/render-pipelines/universal-render-pipeline/introduction/urp-concepts/rendering-paths/deferred-rendering-path"
tested_editor_versions: []
---

# URPのForward・Forward+・Deferred・Deferred+選択

> 原典: Unity Technologies『上級 Unity クリエイター向け URP 入門 — Unity 6 版』（2024年）、PDF p.33–36, 185–187。Unity 6000.3 公式文書を2026-11-06に照合。書籍の実験値・画面名は発行時点のもの。

## 結論

**ライト数・透過・MSAA・帯域幅・GPUの特性・描画CPU時間**で選択する。Forward+は単純な上位互換ではない。eBookの「Forward+で常に高速」「低性能端末なら必ずDeferred」といった読み方は避ける。

| 経路 | 特徴 | 採用候補 | 注意 |
| --- | --- | --- | --- |
| Forward | オブジェクト単位の追加ライト制限を適用 | ライトが少ない・構成が単純・互換性重視 | ライト数が増えると制限に突き当たる |
| Forward+ | 画面のタイル／クラスタを使うライトカリング | 局所ライトが多い・追加ライト上限を避けたい | カリング負荷、シェーダーバリアント、実機の特性に注意 |
| Deferred | G-bufferにジオメトリ情報を書き、後段でライティング | 不透明物体と多数のライト | G-bufferのメモリ・帯域幅、MSAAや透明物体の扱いに制限 |
| Deferred+ | Deferredの不透明描画に加え、透明物体とForward-only不透明パスではForward+を利用 | 多数のライトとForward-only描画を併用する構成 | Forward+のライト上限とDeferred系のG-buffer負荷を両方確認 |

## 公式に確認した挙動

- eBook（2024年版）はForward / Forward+ / Deferredの3方式を扱うが、Unity 6000.3公式マニュアルには**Deferred+も掲載**されている。Deferred/Deferred+にはShader Model 4.5以上が必要で、OpenGL / OpenGL ESでは利用できない。
- Unity 6000.3ではForwardがURPのデフォルト経路。Forward+ではオブジェクト単位のライト上限はなく、**カメラ単位の可視ライト上限は残る**。
- Forward+ではURP AssetのMain Light、Additional Lights、Additional Lights > Per Object Limitの設定を無視する。Forwardでの「Per Object Limit=4」をForward+に流用しない。
- eBook p.35の表は列見出しに「Forward+」が重複する箇所があり、左端は本文の文脈からForwardを意図したものと判断できる。数値は版依存のため現行仕様を優先する。
- GPU Resident Drawerの**個別有効化ページ**はForward+を要件としている一方、**公式機能比較表**にはForward+ / Deferred+対応と記載がある。差異の扱いと未検証事項は[GPU Resident Drawer](../performance/gpu-resident-drawer.md)を参照する。

## 失敗条件・代替案

- 透過面が多い場合、Deferredのメリットは不透明面と同じようには得られない。
- Forward+がCPU最適化とは限らない。Light Cullingと実際のDraw負荷をProfilerで分離する。
- 追加ライトが少ないならForwardの方が総コストが低い可能性がある。

## 実測設計

同一Scene・同一Shader Variant条件でForwardとForward+を切替え、①Render Thread、②CPU Culling、③GPU Frametimes、④Shadow/Lighting Pass、⑤画質を比較。MSAA・Shadow・Volume設定まで同時に変えない。

## 確認範囲

- Source: 上記eBook該当ページ、およびPropertiesに列挙したUnity公式マニュアルを参照。
- Static / Compile / Editor / Player / Device / Performance / Visual: **未実施**。この記事はUnity Editor・実機での動作保証ではない。
