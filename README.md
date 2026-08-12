# AI Video Generation Skills

一組可直接交給 Codex／AI 代理使用的影片生成 Skill，將本機 MiniMax H3、ComfyUI、可控實驗與交付流程整理成可重複執行的作業系統。本 Repo 不取代 MiniMax 官方 H3 Skills；官方 Skill 負責最新提示詞格式與題材模板，本 Repo 負責本機執行、生產約束、實驗驗證與交付。

## 收錄內容

- `video-generation`：模型無關的影片製作主流程，涵蓋企劃、分鏡、T2V／I2V／V2V、ComfyUI 工作流選擇、受控實驗、失敗診斷、音訊字幕、剪輯、放大與平台交付。
- `h3-production-prompt-compiler`：在官方 `h3-prompt-writing` 之上加入鏡頭契約、禁止事項、參考素材防洩漏、A/B 不變量及生成後驗收；不與官方 Skill 同名，也不宣稱取代官方格式。
- `install-minimax-h3-local`：Windows／NVIDIA 本機環境檢查、安裝、驗證、啟動、操作與基準測試；包含 RTX 5080 16GB 的實測基線，也提供其他 GPU 的最小驗證流程。

三份 Skill 內含經過整理的參考文件、工作流資產、驗證腳本，以及去識別化的實驗資料。Repo 不包含模型權重、原始影片、個人工作區筆記或憑證。

## 建議安裝順序

先安裝 MiniMax 官方 `h3-prompt-writing`，讓 AI 使用最新官方 T2VA、I2VA、FL2VA、L2VA 與 Ref2VA 格式：

```powershell
npx skills add https://github.com/MiniMax-AI/MiniMax-H3 --skill h3-prompt-writing
```

可先列出官方目前提供的題材型 Skills，再依產品廣告、品牌影片、MV、動畫或遊戲等任務選裝；不要無條件安裝全部：

```powershell
npx skills add https://github.com/MiniMax-AI/MiniMax-H3 --list
```

官方來源與內容：[MiniMax-AI/MiniMax-H3/skills](https://github.com/MiniMax-AI/MiniMax-H3/tree/main/skills)。若 AI 具備 Skill 安裝能力，它在 H3 任務中應先檢查官方 `h3-prompt-writing` 是否存在；缺少時，在取得安裝授權後使用上述官方來源安裝。無法安裝或離線時，才使用本 Repo 的內建規格快照並明確標示可能落後。

安裝後應使用目前代理環境的 Skill 驗證器檢查。MiniMax 官方 Skill 在 2026-08-12 的版本含可選 `compatibility` frontmatter；若 Codex 驗證器只因不支援這個欄位而失敗，可從本機安裝副本移除該單行再重驗，不能改寫官方 Skill 本文。其他錯誤應停止並重新查明，而不是自動修補。

接著把本 Repo 所需資料夾完整複製到 Codex 的個人 Skill 目錄：

```powershell
Copy-Item -Recurse .\skills\video-generation $env:USERPROFILE\.codex\skills\
Copy-Item -Recurse .\skills\h3-production-prompt-compiler $env:USERPROFILE\.codex\skills\
Copy-Item -Recurse .\skills\install-minimax-h3-local $env:USERPROFILE\.codex\skills\
```

開啟新對話後，可直接描述目標，例如：「替我規劃並生成 15 秒、三鏡頭的直式產品廣告」或「檢查這台電腦能否安裝 MiniMax H3」。AI 會依 Skill 的路由規則載入必要參考資料與腳本。

## 使用原則

- 先做硬體與最小生成驗證，再採用任何效能數字；不同 GPU、驅動、Torch、ComfyUI 版本都可能改變結果。
- 將實測結果、外部作者宣稱與尚未驗證的假設分開記錄。
- 商用前自行確認模型、LoRA、自訂節點、字型、音樂及素材的授權。
- 對公開平台輸出，應另外檢查畫質、字幕安全區、音量、內容政策與來源可追溯性。

## 授權

本 Repo 的原創 Skill、文件與腳本採 [MIT License](LICENSE)。外部專案與模型仍受各自授權條款約束；文件中的連結與名稱不表示其內容改採 MIT。
