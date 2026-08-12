# AI Video Generation Skills

一組可直接交給 Codex／AI 代理使用的影片生成 Skill，將本機 MiniMax H3、ComfyUI、提示詞、可控實驗與交付流程整理成可重複執行的作業系統。

## 收錄內容

- `video-generation`：模型無關的影片製作主流程，涵蓋企劃、分鏡、T2V／I2V／V2V、ComfyUI 工作流選擇、受控實驗、失敗診斷、音訊字幕、剪輯、放大與平台交付。
- `h3-prompt-writing`：把自然語言需求編譯成 MiniMax H3 的 T2VA、I2VA、FL2VA、L2VA 或 Ref2VA 提示結構。
- `install-minimax-h3-local`：Windows／NVIDIA 本機環境檢查、安裝、驗證、啟動、操作與基準測試；包含 RTX 5080 16GB 的實測基線，也提供其他 GPU 的最小驗證流程。

三份 Skill 內含經過整理的參考文件、工作流資產、驗證腳本，以及去識別化的實驗資料。Repo 不包含模型權重、原始影片、個人工作區筆記或憑證。

## 安裝

把所需資料夾完整複製到 Codex 的個人 Skill 目錄：

```powershell
Copy-Item -Recurse .\skills\video-generation $env:USERPROFILE\.codex\skills\
Copy-Item -Recurse .\skills\h3-prompt-writing $env:USERPROFILE\.codex\skills\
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
