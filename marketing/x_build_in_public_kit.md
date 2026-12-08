# Official Build-in-Public X Launch Kit (100% Transparent Maker Growth)

> **Account Hygiene & Compliance Principle**
> - Operate ONE transparent official **Maker / Tool Studio** X account (e.g., `@DramaSubAI` or `@HazelhollowLabs`).
> - Clearly state in the bio that you are the creator/publisher of DramaSub & Creator Ops Skills.
> - **Never** use a secondary account pretending to be an unrelated "regular user" to fake-review or shill your own AI account, and **never** cross-engage (`like`/`reply`/`repost`) between this English product account and any unrelated personal or regional accounts.

---

## 1. Official Profile Setup (English — Targets USD Buyers & Developers)

- **Display Name**: `DramaSub · Local AI Video Tools` (or `Hazelhollow Labs`)
- **Bio**:
  `Building open-source local AI tools & Agent Skills for short-drama creators. Translate 9:16 videos locally with soft hard-sub blur masking ($0/min). MIT CLI + Pro Studio 👇`
- **Website Link**: `https://YOUR_GITHUB_USERNAME.github.io/dramasub/`
- **Pinned Image**: `docs/assets/dramasub_card.png` (1000×1000 HD product card)

---

## 2. First 5 Authentic "Build in Public" Posts (Zero Fake Hype)

### Post 1 — Launch Announcement (Pin This Tweet + Attach `dramasub_card.png` or 15s Before/After Clip)
> I got tired of cloud video translators charging $1/min — or cropping off 25% of vertical videos just to hide hardcoded Chinese/Korean subtitles.
>
> So I open-sourced **DramaSub** (MIT):
> - Local Whisper ASR via FFmpeg PCM pipe
> - Soft Gaussian blur band over original subs (zero face crop)
> - Styled 9:16 ASS captions + Apple Silicon / NVENC GPU export
> - Drop-in `SKILL.md` for AI coding agents
>
> Free CLI on GitHub 👇
> https://github.com/YOUR_GITHUB_USERNAME/dramasub

### Post 2 — Technical Pain Point Demo (Attach Side-by-Side Frame of `--blur-band`)
> Quick tip if you localize vertical C-Dramas or K-Dramas for TikTok/Reels/Shorts:
>
> Don't crop the bottom 20% to hide burned-in subs. It destroys the framing.
>
> We built a 1-flag soft blur mask (`--blur-band --blur-y 75 --blur-h 15`) that blurs only the subtitle band, then burns crisp yellow/gold ASS captions directly on top.
>
> 15-second 1080p clip renders in ~6s on Apple Silicon with `h264_videotoolbox`.

### Post 3 — Agent Skills Ecosystem Hook (Targets AI Agent Developers)
> Packaged 3 production Agent Skills (`SKILL.md` + scripts) we actually use daily into one MIT GitHub repo:
>
> 1. `short-drama-localizer` — local 9:16 video translation & batch concat
> 2. `hd-promo-poster-kit` — JSON → crisp 1000×1000 & 1080×1350 promo PNGs via headless Chrome (no blurry AI text)
> 3. `social-copy-compliance-guard` — pre-publish title-cap & risk-word linter
>
> Drop straight into Antigravity / Claude Code / Codex:
> https://github.com/YOUR_GITHUB_USERNAME/creator-ops-skills

### Post 4 — Why It's 100% Free Open Source (Developer Community Hook)
> Everything in DramaSub + our 3 Creator Ops Agent Skills is 100% free and MIT open source on GitHub.
>
> No subscriptions, no per-minute cloud tax, no telemetry. Fork it, drop the `SKILL.md` into your agent, and adapt it to your own workflow.
>
> More open-source AI agent utilities dropping soon — follow along as we build in public.

### Post 5 — Batch Compilation Workflow Tip
> Localizing a 60-episode authorized series manually is miserable.
>
> Two commands in DramaSub:
> `dramasub batch ./raw_eps -o ./en_eps --source zh --target en --blur-band --workers 2`
> `dramasub concat ./en_eps -o ./season1_binge.mp4`
>
> Runs locally overnight, exports clean `.srt` + `1080×1920` MP4s ready for upload.

---

## 3. Future Paid SaaS Checkout Note (Paddle — When Ready for a High-Value Commercial Product)

- Keep `dramasub` and `creator-ops-skills` **100% free & MIT** to build GitHub stars, developer trust, and organic X/search distribution.
- Apply for **Paddle** (`5% + $0.50`, Merchant of Record, global tax handled, supports US LLC `HAZELHOLLOW REUTERSKIOLD LLC`) **once a dedicated commercial web/SaaS product is live** with clear Pricing, Terms of Service, Privacy Policy, and Refund Policy pages (Paddle rejects bare or unfinished repositories).
