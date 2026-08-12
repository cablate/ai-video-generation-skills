# Audio, approved speech, music, lip sync, and captions

Treat audio as a designed production layer. A file can contain a valid audio stream while failing wording, synchronization, loudness, peak, speaker approval, or platform delivery. Keep the unchanged generated master and create labeled derivatives.

## 1. Route by required truth

| Requirement | Route | Acceptance proof |
| --- | --- | --- |
| generative ambience/foley only | retain H3 native audio if semantically useful | full listening, sync, LUFS/peak |
| exact narration/dialogue | approved external voice -> ASR text QA -> timing/alignment -> optional lip sync -> final-res captions -> deterministic mix | exact/threshold ASR, alignment sanity, speaker approval, decode, loudness/peak |
| exact music/lyrics/master | approved master is timeline authority; generate visual performance separately | waveform/offset evidence and human listening |
| approximate generated vocal texture | native/reference conditioning allowed | explicitly label non-exact; transcript and artifact review |
| subtitles/title/CTA | deterministic final-resolution graphics | exact text, safe area, full playback/platform preview |

H3 reference-audio wording such as `fully_copy` is not a mux. Local Ref2VA waveform correlations stayed near 0.02-0.36 and requested Mandarin lyrics failed transcription. If exact audio is contractual, restore the approved signal deterministically after visual generation.

## 2. Measure four separate gates

1. Stream validity: codec, channels, rate, duration, decode.
2. Semantic sync/content: event timing, intelligibility, requested words/lyrics.
3. Loudness: integrated LUFS; native local H3 masters ranged roughly -25.34 to -12.54 LUFS, with an even quieter L2VA case at -31.13.
4. Peak/headroom: sample peak and approximate true peak after the final lossy encode.

Gain alone cannot repair a quiet transient-heavy track already near 0 dBTP. Use `summarize-audio-levels.py` for screening, `analyze-loudness.py` for LUFS/approximate true peak, and `normalize-video-audio.py` only after a delivery target is chosen. Re-measure the encoded derivative; keep the native master unchanged. The approximate 4x true-peak result is not certified broadcast metering.

Use `compare-audio-waveforms.py` when a copy/reuse claim matters. Compare decoded, channel-normalized, sample-rate-aligned signals and report zero-lag/best-lag correlation plus offset; container duration equality is insufficient.

## 3. Approved voiceover and Traditional Chinese captions

The deterministic route is `scripts/run-approved-voiceover-subtitle-pipeline.ps1`. It orchestrates the Python tools below and FFmpeg while preserving an audit summary.

1. Preserve the approved clean visual and approved voice file with hashes.
2. Transcribe offline with `transcribe-qwen3-asr.py`.
3. Compare approved text with `evaluate-asr-text.py`. Normalize Traditional/Simplified variants with OpenCC when the language requires it. Use exact match when copy is contractual; a score such as 0.98 still means a wrong word.
4. Align with `align-qwen3.py` only after content passes. Reject pathological output: excessive zero-duration tokens, one token occupying most of the utterance, non-monotonic times, or major uncovered spans.
5. Convert accepted timing to ASS with `alignment-to-ass.py`. When alignment is unreliable, use supplied timing or a clearly labeled approximate fallback; never fabricate precision.
6. Optional external-master lip sync occurs before final captions/graphics.
7. Render captions at final crop/resolution, assemble approved audio once, force explicit CFR/time-base/frame policy, and validate complete playback.

The pipeline accepts literal approved text or a non-empty UTF-8 transcript file; do not confuse a filename with spoken content. A clean local Mandarin route achieved normalized ASR similarity 1.0 and 0% zero-duration forced-align tokens. It produced 1080x1920, 124 frames, 24fps at about -17.28 LUFS/-2.85 dBTP. That proves this speech sample and stack, not pronunciation quality, speaker approval, native H3 dialogue, or lip sync.

Caption position is composition-specific. A lower-third accepted on half-body beauty footage covered lower legs/shoes in a full-body fitness shot; a top placement in verified empty space was used instead. Inspect face, hands, product, contact points, feet, CTA/title-safe regions, and platform UI on the actual final frame.

## 4. Singing/dancing and music-video route

For a short performance, the approved master audio is the clock:

1. hash and probe the master; determine exact frame budget at delivery FPS;
2. generate a clean visual performance with adequate face size, visible mouth, stable body/wardrobe, and no required generated text;
3. transcribe only for lyric/caption QA; singing-oriented forced alignment may be pathological and must be screened;
4. optionally lip-sync the accepted visual to the master;
5. render title/subtitles/lyrics deterministically at final resolution;
6. use `run-mv-post-pipeline.py` to coordinate transcription QA, title/caption rendering, and deterministic assembly; lower-level tools include `render-title-card.py` and `assemble-mv.py`;
7. restore the approved master and validate offset, waveform correlation, CFR frames, codecs, loudness/peak, and normal-speed playback.

One local ten-second H3 singer produced coherent choreography and mouth motion but ASR lyric similarity 0.0. The deterministic post route with a 0.75-second title reached about 0.999803 aligned waveform correlation at a measured 0.768-second offset. Exact audio was achieved by assembly, not generative conditioning.

## 5. MuseTalk 1.5 on Windows/Blackwell

Use MuseTalk only when an external approved voice/music master needs stronger visible mouth timing. It does not repair identity, body motion, edit rhythm, audio quality, or poor face visibility.

Keep it isolated from ComfyUI/H3:

- Windows Python 3.10.20, PyTorch 2.12.1+cu130, FP16 in the locally proven stack;
- run H3 and MuseTalk sequentially on 16GB;
- freeze model/repository versions and preserve the pre-lipsync clean visual;
- use `scripts/run-h3-musetalk-delivery.py` for the proven one-command route;
- use `scripts/evaluate-syncnet.py` only as controlled screening, never as the sole perceptual approval.

The local 243-frame, 480x864, 24fps performer run used 48.26 seconds and 8,603 MiB observed whole-GPU peak warm; a fresh replay used 56.807 seconds and 9,201 MiB. Face detection covered all 243 frames. Controlled SyncNet aligned mean cosine improved from 0.347701 to 0.482887 (+38.88%). After the 0.768-second title offset, restored approved audio reached 0.997691 aligned waveform correlation in that delivery. Evidence is `locally_benchmarked` for one sample and exact stack; require human review for mouth plausibility, face warping, teeth, profile turns, occlusion, and identity.

## 6. CFR and deterministic assembly rules

- Do not inherit generated audio accidentally when joining clips.
- Use one declared frame rate/time base and verify decoded frames. `-frames:v` alone does not create a missing terminal frame.
- If video is shorter than approved audio, extend only by a declared method such as a deliberate hold; do not hide the mismatch.
- Apply crop/upscale before captions, titles, logos, and CTA so graphics remain sharp and correctly placed.
- Avoid repeated lossy audio encodes; mix/master once into the delivery derivative.
- Measure loudness/peak after all edits and after the final codec.
- Keep clean visual, approved audio, caption/title source, alignment/ASR reports, final master, platform derivatives, and hash-bearing manifest.

## 7. Failure and repair routing

- Wrong words: revise/re-record approved speech or ASR text gate; more H3 steps do not help.
- Pathological singing alignment: use supplied/manual/beat timing or approximate caption segments and disclose it.
- Mouth timing weak but face is usable: MuseTalk candidate, then full visual QA.
- Audio is quiet but near peak: dynamic/loudness treatment, not blind gain.
- Clip-to-clip room changes: reject native branches or use one continuous approved ambience bed plus intentional foley.
- Caption covers action: re-place from final composition, not a universal bottom margin.
- Waveform correlation low: conditioning was reference-only; deterministic mux the approved source.
- Final master clicks/clips or duration differs: fix assembly/time base/mix, then revalidate the complete encoded program.
