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

### Post 4 — Open-Core Monetization Transparency (Indie Hacker Audience)
> Open-core structure for our creator toolkit:
>
> - CLI + Agent Skills: 100% free & MIT open source on GitHub
> - Studio Pro ($29 one-time): visual local web UI, AI voiceover dubbing presets, 3:4 cover generator, 1-click Mac/Win launcher
>
> No subscriptions, no per-minute cloud tax. Built for solo short-drama editors and agencies.

### Post 5 — Batch Compilation Workflow Tip
> Localizing a 60-episode short drama manually is miserable.
>
> Two commands in DramaSub:
> `dramasub batch ./raw_eps -o ./en_eps --source zh --target en --blur-band --workers 2`
> `dramasub concat ./en_eps -o ./season1_binge.mp4`
>
> Runs locally overnight, exports clean `.srt` + `1080×1920` MP4s ready for upload.

---

## 3. USD Checkout Setup Checklist (HAZELHOLLOW REUTERSKIOLD LLC)

> **Note (2026)**: Lemon Squeezy stopped accepting new stores and is winding down (ending March 31, 2027). Use an active Merchant of Record (MoR) instead:

1. Choose an active Merchant of Record (handles global VAT/sales tax automatically):
   - **Polar.sh** (recommended for GitHub open-source tools: sign in with GitHub, `$0/mo`, `5% + $0.50`)
   - **Creem** (lowest flat MoR fee: `3.9% + $0.40`, `$0/mo`, no international card surcharge)
   - **Paddle** (`5% + $0.50`, enterprise-grade, supports select localized wallets)
   - **Gumroad** (`10%` flat, fastest zero-website setup for initial validation)
2. Connect your US LLC (`HAZELHOLLOW REUTERSKIOLD LLC`) + US business bank payout.
3. Create 2 products / variants:
   - **DramaSub Studio Pro** — `$29` one-time (attach packaged zip of local Web Studio UI + launchers)
   - **DramaSub Agency License (5 seats)** — `$49` one-time
4. Copy the two checkout URLs and replace `YOUR_PRO_CHECKOUT_URL` / `YOUR_AGENCY_CHECKOUT_URL` in `docs/index.html`, then push to GitHub Pages.
