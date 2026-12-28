---
name: unitydb-srp-batcher-refactor
description: Unity 6以降のURPなどで、既存のRenderer・Material更新処理をSRP Batcher対応に改修する、または互換性を診断するときに使う。Frame DebuggerでSRP Batchから外れる、Objects have different materials、MaterialPropertyBlock（MPB）での個別色・発光・数値の変更、Shader Variantによる分断が対象。一般的なパイプライン移行やDraw数削減だけの依頼には使わない。
---

# SRP Batcher互換性を保つ改修

目標は見た目・制御契約を維持し、対象Drawを意図した経路で描画すること。調査・Reviewは診断と最小修正案まで。改修依頼なら許可されたSourceを変更して検証する。Skill自体はProject編集や実行の権限を付与しない。

[編集ガイド](../../../AGENTS.md)と[開発規約索引](../../../development/README.md)から作業に該当する本文を読む。[Rendering規約](../../../development/rendering-standards.md)、[URP規約](../../../development/shader-performance/unity-urp-policy.md)、[SRP Batcherの仕組み](../../../domain/rendering/urp/performance/srp-batcher.md)を参照する。以下の公式根拠はUnity 6.0 URP。別Version・他SRPでは対象Packageの仕様と実装を照合する。

## 1. どのDrawが外れたかを特定する

1. Editor、RPとPackage版、Platform・Graphics API、使用中のQualityとRP Asset、SRP Batcher設定を確認。対象Camera、描画タイミング、Renderer種別、Materialスロット、Shader、Passを特定する。通常のMeshRenderer / SkinnedMeshRendererと、明示Draw、Particle、Instancing、BRG・GPU Resident Drawerを区別する。別経路を意図している場合は互換化を強行しない。
2. Frame Debuggerで対象イベントと直前のイベントを比較する。URPの例ではRender Opaques / Render Transparents配下の `RenderLoopNewBatcher.Draw` を展開する。表示名は版に依存する。**経路外のDraw** と **経路内の別SRP Batch** を分ける。`Objects have different materials` 単独では原因未確定。同じVariantなら異なるMaterialでも同一SRP Batchに入り得る。
3. 経路外ならShader Inspectorの互換表示を確認。カスタムShaderは組み込み変数の `UnityPerDraw`、Material定数の単一 `UnityPerMaterial` と全Pass間のレイアウト一致を点検する。Shader側の問題をMaterial複製で解決しない。経路内の分断ならPass・Shader・有効Keyword・描画順を比較し、差が必要か判断する。外部契約変更は承認範囲を確認する。
4. C#の呼出元から `SetPropertyBlock` まで追う。MPBの生成・取得や `Shader.PropertyToID` だけでは適用の証拠にならない。Renderer全体とindex指定の両方、他Component・アニメーションによる再設定を調べる。実行可能なら同一条件で対象の上書きだけを外した比較を行う。SourceやCaptureが不足する場合は仮説と不足証拠を明記する。

## 2. 更新単位から最小変更を選ぶ

対象プロパティの型、初期値、更新頻度、補間・中断・再開、共有範囲、生成・解放責任を既存Sourceから決める。既存の専用Materialがあれば再利用する。

| 条件 | 選択 |
| --- | --- |
| 固定値、または有限状態の即時切替 | 既存Material Assetを優先し、必要な状態だけ用意して対象スロットを差し替える。 |
| 個別に連続変化 | 初期化時に元Materialから独立した状態ごとに一度だけ複製し、必要な値だけ更新する。 |
| 同じ元Material・同じ全設定・同じ変化と寿命 | グループで複製を1つ共有し、所有者が一度だけ更新・解放する。同期してもTextureや開始値が違えば一括共有しない。 |
| 多数が独立して毎フレーム変化 | 複製数、Native Memory、定数更新と既存のInstancingへの影響を比較する。性能改善が目的なら測定前に一律置換を決めない。 |

### 移行時の注意

- MPBはindex指定があればそのブロックが全体指定より優先される。対象値が有効なブロックに無ければ元Materialの値を使う。上書き済みの開始値や同居する他プロパティを失わない。所有する書込を撤去し、適用済みで残る上書きだけを移行後に該当スコープの `SetPropertyBlock(null)` または `SetPropertyBlock(null, index)` で解除する。他者の値を一括消去しない。他のMPBが残る場合は互換性回復を断定しない。
- 単一スロットなら `new Material(targetRenderer.sharedMaterial)` を `sharedMaterial` に割り当てる。複数なら `sharedMaterials` の対象要素だけを差し替えて配列を再設定する。共有Asset本体を書き換えず、毎フレームの複製や配列取得を避ける。
- 所有者の終了時（例として `OnDestroy`）に、生存するRendererがまだ自分の複製を参照していれば元の割当を戻す。最後の利用終了後に自分が生成したMaterialだけを `Destroy` する。無効化・再有効化やプール再利用時の既存契約を守る。

### MPBからMaterialへ色を移す場合（Unity 6.0）

- 旧API、Shaderのプロパティ型・属性、実行時の色空間を確認する。`MaterialPropertyBlock.SetColor` は入力をsRGBとして扱い、Linear環境でRGBを変換する。`Material.SetColor` の変換はプロパティの宣言にも依存する。同じ値を渡すだけで見た目が一致するとは限らない。
- 旧MPBの `SetColor` と同じsRGB入力を維持する場合、`QualitySettings.activeColorSpace == ColorSpace.Linear` で対象が `[HDR]` のColorまたは `[Gamma]` のColor/Vectorなら、`Material.SetColor` に変換前の色を渡す。自動変換があるため手動変換を重ねない。対象にこれらの属性がなく自動変換されない場合に限り、補間後の色を `Color.linear` で変換して渡す（RGBのみ、Alphaは維持）。Gamma環境では手動変換しない。
- Unity 6.0の公開C#実装では `Material.SetColor` と `Material.SetVector` は同じ内部入口を呼ぶ。API名だけで変換の有無を判断しない。公式仕様と対象Shaderの宣言を照合し、対象版での実際の表示を確認する。同じ色・変換条件の複数スロットではループの前で一度だけ手動変換する。元から生の数値を渡すUV等には適用しない。
- 変換理由と処理内容を日本語で簡潔にコメントする。例「自動変換のないプロパティで旧MPBと同じ明るさを保つため、Linear環境だけRGBを変換する。」

### 適用例：発光色とLightの同期

Animatorを追加しない依頼ではスクリプト制御を維持する。初回の色適用より先にプロパティIDと対象Materialを初期化する。途中反転時に現在色から再開する仕様なら、補間と同じ色空間で現在色を保持し、次の遷移開始時に取得する。Shader用に変換した色を補間に戻さない。毎フレーム開始色を取り直さない。`Light.color` 自体をMPB使用の原因に含めず、元の同期・補間を保つ。

発光が `_EMISSION` で制御され、黒で同等に消灯できる場合は、Keywordを有効のまま発光RGBを黒にする案を比較する。HDR値、発光Map、GI、消灯中のGPU負荷と[PlayerのVariant保持](../../../development/shader-performance/variant-policy.md)を確認する。独自Shaderに同名Keywordを仮定しない。

## 3. 結果を分けて報告する

- **挙動**：初期・中間・終端・途中反転、別個体への波及、別スロット、破棄・再生成を確認。変更したSourceの規約Review、利用可能なCompile・Testを行う。
- **見た目**：同じ照明・露出で移行前後の初期消灯、補間中、点灯、途中反転を比較する。黒だけでは変換差を検出できないため、中間調とHDR値も確認する。対象のGamma・Linear環境ごとに結果と未検証範囲を記録する。
- **互換性**：同じCamera・Pass・状態でShader InspectorとFrame Debuggerを再確認し、対象Drawの経路と残る分断理由を記録する。
- **性能**：[計測指針](../../../domain/rendering/urp/performance/urp-performance-profiling.md)に従い、同一端末・Player・負荷でウォームアップ後のCPU Main / Render Thread、GPU時間、SetPass、Draw、Material数・メモリを比較する。経路復帰だけで高速化やDraw削減を主張しない。

原因と根拠、選んだ方式と代償、変更箇所、確認結果、未検証事項を簡潔に返す。静的判断、ユーザー提供の観測、自分の実測を分ける。

## 公式資料（2026-12-23確認）

[互換条件](https://docs.unity3d.com/6000.0/Documentation/Manual/SRPBatcher-Materials.html) / [Frame Debugger](https://docs.unity3d.com/6000.0/Documentation/Manual/SRPBatcher-Profile.html) / [MPBの優先順位と解除](https://docs.unity3d.com/6000.0/Documentation/ScriptReference/Renderer.SetPropertyBlock.html) / [Materialの複製](https://docs.unity3d.com/6000.0/Documentation/ScriptReference/Material-ctor.html)

色変換（2026-12-28確認） [MaterialPropertyBlock.SetColor](https://docs.unity3d.com/6000.0/Documentation/ScriptReference/MaterialPropertyBlock.SetColor.html) / [Material.SetColor](https://docs.unity3d.com/6000.0/Documentation/ScriptReference/Material.SetColor.html) / [Material.SetVector](https://docs.unity3d.com/6000.0/Documentation/ScriptReference/Material.SetVector.html) / [QualitySettings.activeColorSpace](https://docs.unity3d.com/6000.0/Documentation/ScriptReference/QualitySettings-activeColorSpace.html) / [MaterialのC#実装（固定SHA）](https://github.com/Unity-Technologies/UnityCsReference/blob/148f752d2b400d2bb2ac9d90bdcfa4e40c9c7b57/Runtime/Export/Shaders/Material.cs#L124-L127) / [Color.linearのC#実装（固定SHA）](https://github.com/Unity-Technologies/UnityCsReference/blob/148f752d2b400d2bb2ac9d90bdcfa4e40c9c7b57/Runtime/Export/Math/Color.cs#L180-L185)
