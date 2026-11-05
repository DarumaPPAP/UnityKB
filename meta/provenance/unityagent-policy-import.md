---
title: "UnityAgent規約からUnityKBへの移植記録"
type: reference
status: draft
source_checked: 2026-11-05
---

# UnityAgent → UnityKB 規約移植記録

## 参照したRepositoryとRevision

- Repository: [DarumaPPAP/UnityAgent](https://github.com/DarumaPPAP/UnityAgent)
- 参照Branch: `main`（2026-11-05、読み取りのみ）
- **参照Commit SHA**: `eb055f1df06dfeafecdc1e1538e3bf8b1ec397bd`
- 確認日: 2026-11-05

| 元ファイル | 確認したBlob SHA（Git上のファイル識別） | 移植先 |
| --- | --- | --- |
| `AGENTS.md` | `072f575d68bed3258bc748d7d6f07c6be060c3c0` | [検証方針](../../development/validation-policy.md) |
| `src/unityagent/policy/user/user-policy.yaml` | `88f7dd241739a9873f4fdb1b233fcbb1357ef890` | [設計](../../development/engineering-principles.md)、[検証](../../development/validation-policy.md)、[Shader](../../development/shader-review.md) |
| `docs/standards/ENGINEERING_DESIGN_PRINCIPLES.md` | `8c882289e647d7f5510c48099eed022838322484` | [設計](../../development/engineering-principles.md) |
| `docs/standards/CODE_FORMATTING_STANDARDS.md` | `33a45e505a3b1ba4393c8303523f4b794c7165b4` | [C#書式](../../development/csharp-style.md) |
| `docs/standards/JAPANESE_CODE_COMMENT_STANDARDS.md` | `bed3666431c57bdeee84c686e81fd3f637746241` | [C#コメント](../../development/csharp-style.md) |
| `docs/standards/TYPE_NAMING_STANDARDS.md` | `022e841962c2e24b33973cfdf7c79d7e461e3509` | [命名](../../development/csharp-style.md) |

## 抽出・変更理由

UnityKBで再利用するのはKISS/YAGNI、保守的なC# Formatting/命名、日本語コメント、Evidence分類、Performance計測、Shaderレビューの**規約の要点**。元ファイルを全文複製せず、UnityKBの独立規約として提案している。変更理由はUnityKBをUnityAgentの自動実行ポリシーではなく、技術知識・採用判断の記録に利用するため。

## 除外したもの

Orchestration、Task Graph、Approvalフロー、Provider、SubAgent、Runtime、Persistence、UnityAgent固有CLI・Skillの操作手順、Branch運用の強制。これらはUnityKBの責務ではないためコピーしない。

## レビュー境界

本文の要約が適切かは利用者のレビューが必要。`status: draft`からの変更は独立した採用判断であり、移植元の後続Commitを自動的に取り込まない。出典の現在内容と矛盾した場合、SHA固定資料と差分を確認して更新する。
