# AI Video Generation Skills

把「一句影片想法」轉成可安裝、可生成、可驗收、可重做的 AI 影片製作流程。

這個 Repo 是給 Codex 與相容 Agent Skills 的 AI 代理使用，不是提示詞收藏。它整理了本機 MiniMax H3／ComfyUI 安裝、影片企劃與分鏡、H3 生產提示詞、受控效能實驗、剪輯、語音字幕、放大及平台交付。目標是讓 AI 不只會按下生成，而是能交付一支知道怎麼做、為何這樣做、失敗後怎麼修的影片。

> 本 Repo 不取代 [MiniMax 官方 H3 Skills](https://github.com/MiniMax-AI/MiniMax-H3/tree/main/skills)。官方 `h3-prompt-writing` 負責最新 H3 格式；本 Repo 負責本機執行、生產控制、實驗證據與成片交付。

## 你可以拿它做什麼

- 在 Windows／NVIDIA 電腦檢查、安裝、啟動並驗證本機 MiniMax H3。
- 把產品、品牌、遊戲 Demo、MV、人物表演或短影音構想拆成可生成的鏡頭。
- 產出 5–15 秒單鏡頭，或將多段素材組成 15–30 秒以上的成片。
- 將精確字幕、Logo、價格、CTA、旁白與音樂留到可控的後製層處理。
- 用固定 prompt、seed、workflow 與參數做低 step／高 step、快取、加速節點或工作流 A/B。
- 驗證影片是否真的可播放、有正確影格／音訊，而不是只看 ComfyUI 顯示成功。
- 針對直式 Reels／Shorts／TikTok 或橫式社群廣告輸出清晰的交付版本。

它特別適合需要反覆產出素材的人：社群短影音、商品與服務廣告、遊戲概念 Demo、品牌視覺、MV／歌詞影片、角色表演，以及模型或 ComfyUI 節點評測。

## 三份 Skill 如何合作

| Skill | 白話功能 | 典型成果 |
| --- | --- | --- |
| [`video-generation`](skills/video-generation/SKILL.md) | 製片與導演系統：決定做什麼、拆幾鏡、怎麼測、怎麼剪與交付 | 製作包、分鏡、受控實驗、成片、字幕／音訊／放大版本、驗收紀錄 |
| [`h3-production-prompt-compiler`](skills/h3-production-prompt-compiler/SKILL.md) | 把已核准鏡頭轉成更可靠的 H3 生產契約 | 動作階段、鏡頭限制、禁止事項、參考素材防洩漏與 QA 門檻 |
| [`install-minimax-h3-local`](skills/install-minimax-h3-local/SKILL.md) | 本機 H3 工程師：檢查硬體、安裝、啟動、操作與測速 | 可用的 ComfyUI/H3 runtime、launcher、workflow、首支驗證影片與 benchmark |

H3 任務的完整路徑是：

```text
你的需求
  -> video-generation 規劃成片與鏡頭
  -> MiniMax 官方 h3-prompt-writing 套用最新格式
  -> h3-production-prompt-compiler 加入生產約束
  -> install-minimax-h3-local 操作本機 ComfyUI/H3
  -> video-generation 驗收、剪輯、字幕、音訊、放大與交付
```

只想使用其他影片模型時，仍可單獨使用 `video-generation`；它的企劃、實驗與交付方法不綁定 H3。

## 安裝

### 方法一：使用 Skills CLI（建議）

先安裝 MiniMax 官方提示詞 Skill：

```powershell
npx skills add MiniMax-AI/MiniMax-H3 --skill h3-prompt-writing -g -a codex
```

再安裝本 Repo 的三份 Skill：

```powershell
npx skills add cablate/ai-video-generation-skills --skill video-generation --skill h3-production-prompt-compiler --skill install-minimax-h3-local -g -a codex
```

想先查看可安裝內容，可使用：

```powershell
npx skills add MiniMax-AI/MiniMax-H3 --list
npx skills add cablate/ai-video-generation-skills --list
```

Skills CLI 支援 Codex 與多種代理；其他代理請依 [Skills CLI 官方文件](https://github.com/vercel-labs/skills) 改用對應的 `--agent` 值。安裝後開啟新對話，讓代理重新載入 Skill。

### 方法二：手動複製到 Codex

Clone 本 Repo 後執行：

```powershell
Copy-Item -Recurse .\skills\video-generation $env:USERPROFILE\.codex\skills\
Copy-Item -Recurse .\skills\h3-production-prompt-compiler $env:USERPROFILE\.codex\skills\
Copy-Item -Recurse .\skills\install-minimax-h3-local $env:USERPROFILE\.codex\skills\
```

不要只複製 `SKILL.md`；`references/`、`scripts/` 與 `assets/` 都是執行流程的一部分。

## 第一次使用：直接貼給 AI

以下指令不要求使用者先懂模型、節點或 ComfyUI。

### 1. 檢查這台電腦並建立 H3

```text
使用 $install-minimax-h3-local 檢查這台電腦是否適合跑 MiniMax H3。先保留既有環境，列出 GPU、VRAM、RAM、磁碟與目前 runtime，再提出最小可行安裝方案。取得必要授權後完成獨立安裝、啟動 ComfyUI，並用一支最小影片證明模型、影像與音訊真的能解碼。
```

### 2. 生成第一支 5 秒影片

```text
使用 $video-generation、官方 $h3-prompt-writing、$h3-production-prompt-compiler 與 $install-minimax-h3-local，替我做一支 5 秒、16:9 的 MiniMax H3 測試影片。先把我的構想整理成一個可驗收鏡頭，使用已驗證的本機 baseline 生成，完成後檢查完整播放、影格、音訊、耗時與輸出路徑，並告訴我最明顯的缺陷。
```

### 3. 製作 15 秒社群廣告

```text
使用 $video-generation 把以下需求製作成 15 秒直式社群廣告。先定義受眾、唯一訊息、三鏡頭節奏、產品不可改變的特徵與驗收標準；先做低成本候選，核准後再生成正式鏡頭。精確 Logo、標題、價格、CTA、字幕與音量請用後製處理，最後輸出平台版並驗證裁切與清晰度。需求：［貼上產品、素材與訴求］
```

### 4. 測試加速或低 step 是否值得使用

```text
使用 $video-generation 與 $install-minimax-h3-local，對［節點／快取／step 設定］做隔離 A/B。先保留穩定環境，預先登記假設、固定 prompt、seed、workflow 與其他參數，只改一個概念變因。比較去噪時間、總時間、VRAM、完整播放、畫面語意、時間一致性與音訊；不要因為影片可解碼就判定品質通過，也不要在未重現前更改正式環境。
```

## 從構想到成片，AI 應該怎麼走

1. **釐清交付物**：用途、觀眾、平台、比例、長度、唯一訊息、素材權利與不可出錯項目。
2. **拆分生成與後製**：場景、動作與質感交給生成；Logo、文字、價格、法規、字幕、核准音訊與精確輸出交給後製。
3. **選擇控制方式**：能用 I2V、首尾影格、參考或延續完成，就不先用最隨機的純 T2V。
4. **先做便宜候選**：用較短、較低 step 或較小規格確認構圖、事件與鏡頭，再投入正式生成。
5. **逐鏡核准**：多鏡影片先固定角色、產品、場景與鏡頭契約，不把整部片賭在一個長 prompt。
6. **只重做壞掉的層**：提示詞、關鍵影格、生成鏡頭、剪輯、音訊、字幕與放大各自修復。
7. **交付前再驗證**：完整解碼與播放、裁切、安全區、字幕、音量、清晰度、授權與來源紀錄。

## 內建能力

`video-generation` 內的工具依成果分為：

| 目的 | 內建能力 |
| --- | --- |
| 製作與分鏡 | 建立／驗證 production pack、製作 animatic、鎖定影格預算與鏡頭契約 |
| 實驗與證據 | 建立實驗紀錄、追加 benchmark、驗證資料集、彙整速度與資源結果 |
| 影片驗收 | 解碼檢查、影格／音訊資訊、首尾影格擷取與受限的像素比較 |
| 多鏡剪輯 | 統一 FPS、解析度與音訊，依精確影格數拼接核准鏡頭並輸出 manifest |
| 語音與字幕 | ASR、文字正確性評估、時間對齊、ASS 字幕、已核准旁白與字幕產線 |
| 音訊與對嘴 | 音量／響度分析、正規化、波形比較、可選 MuseTalk 與 SyncNet 篩檢 |
| 清晰度與交付 | Lanczos 基準、RealESRGAN 路徑、原生 master／放大版／平台版分層保存 |

`install-minimax-h3-local` 另提供主機盤點、模型下載／驗證、launcher 產生器、基準執行器與 H3 workflow／manifest 資產。

## 已整理的實測證據

Repo 內保存的是去識別化、可追溯的結論與結構化資料，不包含使用者原始影片、私人筆記、模型權重或憑證。

- `video-generation` 的基準資料集在 2026-08-11 整理快照有 74 筆結構化紀錄。
- 已建立 Windows 11／RTX 5080 16GB／32GB RAM 的官方 H3 INT8 ConvRot 可行基線；其他 GPU 必須重新做最小生成驗證。
- Spectrum v0.2.5 在兩個 20-step 案例降低約 25.6%–26.8% 全工作耗時，但不是無損結果，也不應預設開啟。
- Turbo v4-600 EMA 在兩個 T2VA 6-step 案例降低約 52.4% 全工作耗時，但會改變視聽軌跡，且 VRAM／相容性與題材邊界仍需逐支 QA。
- Optimization Suite 的通用 PyTorch fallback 在官方 INT8 baseline 上輸出可保持一致，但本機去噪慢 0.88%、整卡峰值多 829 MiB，因此未納入穩定環境；NVFP4／Triton 路線屬於另一套模型與 runtime 實驗。
- 高解析度、放大、低 step、快取、參考角色、Motion Context、語音字幕與多鏡拼接的已知成果及限制，都分別保存在 skill references 中。

這些數字是特定硬體、版本、workflow 與案例的觀察，不是對其他電腦或所有題材的速度承諾。Skill 的價值在於讓代理知道如何重現與重新驗證，而不是背誦一個「最佳設定」。

## 什麼才算完成

一個成功的 ComfyUI job 不等於可交付影片。這套流程要求至少確認：

- 模型、workflow、版本、模式、prompt／參考素材、seed 與參數已記錄。
- 影片能完整解碼與播放，長度、尺寸、FPS、影格數與音訊流符合要求。
- 主體、動作、鏡頭、連續性、文字、聲音與平台裁切通過對應驗收。
- 原生 master、後製 master、放大版與平台壓縮版沒有混為同一種品質聲明。
- 失敗能被分類，下一次只修改一個有理由的層或實驗變因。

## 限制與安全邊界

- 這是一套 AI 代理作業知識與工具，不是任何電腦都能一鍵完成所有影片的應用程式。
- 代理仍需要可操作的本機環境、足夠磁碟與記憶體，以及下載模型、安裝套件或啟動服務所需的授權。
- 不同 GPU、驅動、Python、PyTorch、ComfyUI、模型量化與自訂節點組合都必須重新驗證。
- 精確文字、品牌識別、價格、法律聲明與核准音訊，不應只依靠生成模型猜中。
- 商用前必須確認模型、LoRA、自訂節點、字型、音樂及來源素材的授權。
- 涉及真人、身份模仿、成人內容或平台限制時，仍須另外遵守同意、權利與服務政策；Skill 不會把技術可行性視為使用授權。

## Repo 結構

```text
skills/
  video-generation/
    SKILL.md             # AI 的影片製作主流程
    references/          # 模型、實驗、音訊、後製、硬體與證據
    scripts/             # 可重複執行的驗證與後製工具
    assets/              # 結構化紀錄與製作包模板
  h3-production-prompt-compiler/
    SKILL.md             # H3 生產提示詞與 QA 路由
    references/          # H3 格式離線快照／驗證層
  install-minimax-h3-local/
    SKILL.md             # 本機 H3 安裝、操作與 benchmark
    references/          # 安裝、runtime、實測與延續生成知識
    scripts/             # 主機檢查、模型驗證、launcher 與 benchmark
    assets/              # workflow、manifest 與啟動器模板
```

Skill 資料夾刻意不放額外 README；人類入口集中在本頁，AI 執行指令放在 `SKILL.md`，細節採需要時才讀取的 `references/`，可重複且容易出錯的操作則放進 `scripts/`。

## 更新與驗證

- 官方 H3 prompt 格式以 [MiniMax-AI/MiniMax-H3](https://github.com/MiniMax-AI/MiniMax-H3) 為準。
- 更新本 Repo 後，重新開啟代理對話，並用代理環境的 Skill validator 檢查三份 Skill。
- MiniMax 官方 Skill 若新增代理尚未支援的可選 frontmatter，應先確認只是驗證器相容性問題；不要自行重寫官方本文。
- 外部作者宣稱、已理解機制、本機觀察與可泛化建議必須分開記錄。

## 授權

本 Repo 的原創 Skill、文件與腳本採 [MIT License](LICENSE)。外部專案、模型與素材仍受各自授權條款約束；文件中的連結與名稱不表示其內容改採 MIT。
