---
title: "UnityのDevOpsとAsset共同制作の索引"
type: explanation
status: reviewed
source_checked: 2026-11-08
sources:
  []
---

# UnityのDevOpsとAsset共同制作の索引

提供PDF『Unity 6 で生産性を高めるためのヒント』（2025）p.97–110のDevOps部分を、技術の仕組みと導入判断に分けて整理する。

- [UVCS・Asset Manager・Build Automation・Build Server](unity-cloud-and-git.md)
- [Build Profilesの構成管理](../editor/build-profiles-and-recorder.md)
- [アセットImport自動化](../editor/presets-and-asset-import.md)

## Sourceと判断の分離

原典にはUnity Version Control（UVCS）のShelve、Smart Locks、Manual Checkout、Unity Asset Manager、Cloud Build Automation、Build Serverが紹介される。これらは**Unity製サービスの機能説明**であり、既存GitHub基盤から移行すべきことを意味しない。

UnityKB自身はGitHubを正本として維持する。GitHub以外のサービスを導入する場合は、既存CIとの差分・Console向けSupport・料金・権限・成果物保持・運用責任を別途評価する。

原典：提供PDF p.97–110。サービス契約・実運用の検証は未実施。
