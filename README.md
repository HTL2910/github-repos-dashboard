# 📊 GitHub Repos Dashboard — Hà Thành Long

Automated GitHub repository catalog, zero-rate-limit static Web Dashboard (`data/dashboard.json`), minimal private-repo listing (name + purpose only), and adaptive light/dark Profile README sync.

[![Open Web Dashboard](https://img.shields.io/badge/Open_Web_Dashboard-2563EB?style=for-the-badge&logo=githubpages&logoColor=white)](https://htl2910.github.io/github-repos-dashboard/) [![Ecosystem Map Archify](https://img.shields.io/badge/Ecosystem_Map-Archify-0EA5E9?style=for-the-badge&logo=diagramsdotnet&logoColor=white)](https://htl2910.github.io/github-repos-dashboard/docs/ecosystem-map.html) [![View Profile](https://img.shields.io/badge/Profile_HTL2910-1E293B?style=for-the-badge&logo=github&logoColor=white)](https://github.com/HTL2910/HTL2910) [![Use For Your Profile](https://img.shields.io/badge/Use_For_Your_Profile-16A34A?style=for-the-badge&logo=githubactions&logoColor=white)](https://github.com/new?template_owner=HTL2910&template_name=github-repos-dashboard&name=github-repos-dashboard&description=Automated%20GitHub%20repos%20dashboard%20and%20dynamic%20profile%20README&visibility=public)

**Web Dashboard**: [https://htl2910.github.io/github-repos-dashboard/](https://htl2910.github.io/github-repos-dashboard/)  
**Ecosystem Architecture Map (Archify)**: [https://htl2910.github.io/github-repos-dashboard/docs/ecosystem-map.html](https://htl2910.github.io/github-repos-dashboard/docs/ecosystem-map.html)  
**Updated**: `2026-12-28 03:19 UTC`  
**Total**: **106 repos** (`54` public · `52` private)

> **Using this for your own GitHub Profile?**
> 1. [Use this template](https://github.com/new?template_owner=HTL2910&template_name=github-repos-dashboard&name=github-repos-dashboard&description=Automated%20GitHub%20repos%20dashboard%20and%20dynamic%20profile%20README&visibility=public) (or [Fork this repo](https://github.com/HTL2910/github-repos-dashboard/fork))
> 2. On **your copy's top bar**, open **Actions** → enable workflows *(already enabled if created from template)*
> 3. *(To sync your GitHub Profile & private repos)* Create public repo `<your-username>/<your-username>`, create a Classic PAT (`repo` scope), and save it in **your repo's Settings → Secrets and variables → Actions** as `PERSONAL_ACCESS_TOKEN`
> 4. On **your repo's top bar**, open **Actions → Update Repos Dashboard → Run workflow** (automatically updates your `README.md`, `data/dashboard.json`, and `<your-username>/<your-username>/README.md`)

## ✨ Features

- **Unified Categorization**: `scripts/update_dashboard.py` and `index.html` share identical priority rules (`topics → keyword tokens → language → Other`), keeping `README.md` and Web UI 100% consistent.
- **Zero Rate-Limit Snapshot**: GitHub Actions publishes `data/dashboard.json` alongside `README.md` so visitors load the dashboard without hitting GitHub's 60 req/hr unauthenticated limit.
- **Privacy-Safe Private Repos**: When `PERSONAL_ACCESS_TOKEN` is configured, private repos are fetched via `/user/repos?affiliation=owner` and stripped down to **name and purpose only** — no links, languages, stars, or timestamps.
- **Hardened Web UI & Scoped Pages Deploy**: `index.html` renders strictly with safe DOM APIs (zero `innerHTML` / inline handlers) and `pages.yml` deploys `_site/` (`index.html`, `data/dashboard.json`, and `docs/ecosystem-map.html`).
- **Adaptive Profile README**: Automatically syncs `{owner}/{owner}/README.md` (auto-detecting `main`/`master` default branch) with light/dark `<picture>` cards, dynamic language & tech-stack badges, project highlights, and auto-detected contribution snake.
- **Interactive Ecosystem Map (Archify)**: Standalone showcase architecture diagram (`docs/ecosystem-map.html`) mapping the sync pipeline, web workbenches, and core repository clusters.

## 🗺️ Ecosystem Architecture Map (Archify)

<sub>Interactive standalone Archify diagram ([Mở sơ đồ tương tác tại đây](https://htl2910.github.io/github-repos-dashboard/docs/ecosystem-map.html)):</sub>

[![HTL2910 GitHub Ecosystem Architecture](docs/ecosystem-map-preview.png)](https://htl2910.github.io/github-repos-dashboard/docs/ecosystem-map.html)

## 📌 Pinned Repositories (4)

| Repo | Category | Language | Description | Live |
|------|----------|----------|-------------|------|
| 📌 [**Know-profile-github**](https://github.com/HTL2910/Know-profile-github) | 🌐 Web / Frontend | `JavaScript` | - | [Live](https://htl2910.github.io/Know-profile-github/) |
| 📌 [**github-repos-dashboard**](https://github.com/HTL2910/github-repos-dashboard) | 🌐 Web / Frontend | `Python` | Automated overview & manager for all personal GitHub repositories. Helps the owner and… | - |
| 📌 [**AWS-AI-chatbot**](https://github.com/HTL2910/AWS-AI-chatbot) | 🤖 AI / ML | `TypeScript` | SafeGraph AI - VS Code AI coding assistant with Amazon Bedrock integration, local… | - |
| 📌 [**HTL2910**](https://github.com/HTL2910/HTL2910) | 📁 Other | `-` | Config files for my GitHub profile. | [Live](https://github.com/HTL2910) |

## 📈 Domain Breakdown (Public Repos)

| Domain | Public Repos | Share |
|--------|-------------:|-------|
| 🎮 Unity / Game | **24** | `█████░░░░░░░` 44% |
| 🤖 AI / ML | **15** | `███░░░░░░░░░` 28% |
| 🌐 Web / Frontend | **10** | `██░░░░░░░░░░` 19% |
| 📁 Other | **5** | `█░░░░░░░░░░░` 9% |

## 🔒 Private Repos (52)

| Repo | Purpose |
|------|---------|
| **Adventure_3D** | Unity adventure 3D |
| **AI-Gen-Image-Local** | - |
| **ai-movie-review-pro** | - |
| **ai-voice-assistant** | AI Voice Assistant for customer service |
| **ALl_mockup_app** | mockup for app demo |
| **android-hidden-api-bypass** | - |
| **AR_VR_for_Unity** | AR for Unity |
| **bus_travel** | Travel |
| **chrome-inject** | - |
| **create_model** | create model fbx |
| **dola-render-gateway** | - |
| **Download_Image_sharepoint** | - |
| **face-shake-3d** | 3D portrait bust animator (Three.js PBR + MediaPipe 478 landmarks + speed control + RTMP output) |
| **Fit-Snap** | - |
| **FloorplanToQOC** | FloorplanToQOC predict |
| **From-N-To-N** | research about number |
| **Game-with-AI** | - |
| **Gift** | myGift |
| **haki-releases** | Public APK release mirror for Haki Huyen Thoai |
| **hoplongtech_tool_web** | hoplongtech craw |
| **kahi-ai-pro** | - |
| **kiem-cu-duong-xua** | Kiếm Cũ Đường Xưa — game nhập vai kiếm hiệp 2.5D chơi trên trình duyệt (Vite + TypeScript + PixiJS) |
| **laya_address_vn** | Laya Address VN: Browser ONNX & CPU Backend Vietnamese Address Sufficiency Gates (v1, v2) + Offline Ceiling & 300-Sample Audit Toolkit |
| **Machine-Learning-Model** | Use Machine Learning |
| **Many-feature** | có các chức năng sau này có thể cần dùng |
| **Misumi_data_Tool** | tool |
| **mobile-remote** | Same-Gmail Mobile-to-Mobile Remote Control & Secure File Transfer (Android Kotlin + Express/WS + WebRTC + Web PWA) |
| **muse-10-vn-dealer-sourcing-ai** | MuseAssistantTeam · #10: vn-dealer-sourcing-ai — Bạn là chuyên gia AI Agent Project Manager chuyên về B2B dealer Việt Nam, có hơn 10 năm kinh nghiệm tư vấn cho các hệ thống AI giải quyết vấn đề của nh |
| **muse-6-bxv-address-autofill** | MuseAssistantTeam #6: bxv-address-autofill — Package TypeScript decideAddress cho opilot-pm (BXV Smart Call) |
| **muse-8-bai-toan-doanh-nghiep-hien-tai-trong-tho** | MuseAssistantTeam · #8: Bài toán doanh nghiệp hiện tại trong thời đại AI phát triển (2026)AI không còn là xu hướng tương lai – nó đang trở thành nền tảng cốt lõi của mọi ngành nghề. Đến năm 2026, adop |
| **muse-9-lean-ai-ops-platform** | MuseAssistantTeam · #9: lean-ai-ops-platform — Bản thiết kế kiến trúc & prototype Lean AI Ops Platform cho doanh nghiệp 50 nhân sự |
| **MUSE-TOOL-VIDEO** | Independent Windows tool for Muse account management and image/video automation |
| **MuseAssistantTeam** | Công ty AI nhiều tài khoản Muse: chia việc theo sơ đồ công ty, hỏi đáp, duyệt bài, CEO báo cáo |
| **my-gift** | unity |
| **My_Asset_Unity** | save and test my new asset |
| **my_Game** | gift for me |
| **Onepiece-Asset** | - |
| **React-Native-Example** | Learn Code React |
| **React_web_gift** | private repo gift for friend |
| **Security_Game** | Security in Game |
| **shoot-to-win** | - |
| **SmartPhone-website** | - |
| **stickman-viet** | Làm hàng loạt video người que tiếng Việt 9:16 |
| **studio-clone** | - |
| **suggest-in-day** | Suggest in Day - Offline Flutter Android app with 100,000 daily Vietnamese advice cards and Gift Box VFX |
| **telegram-menu-bot** | bot telegram demo |
| **tiktok-multi-channel-manager** | - |
| **Unity_HDRP_Test** | unity project test feature in HDRP |
| **viai-hub-patch** | ViAI Hub 1.0.0 — bản Full License (patch local, private backup) |
| **XinChaoStudio** | Xin Chao Studio - custom build of Xuong Phim Viet 1.1.9 |
| **zalo-bot** | - |
| **Zalo-MiniApp** | Zalo Mini App - vote feature and future mini apps |

## 🎮 Unity / Game (24)

| Repo | Language | Updated | Stars | Description |
|------|----------|---------|------:|-------------|
| [**vfx-studio-1000**](https://github.com/HTL2910/vfx-studio-1000) | `JavaScript` | `2026-11-29` | 0 | 1,000 Modular Atomic VFX -> 100 Master Choreographed 3D WebGL HDR VFX Studio (Three.js… |
| [**Dem-Lang-Cao-PropHunt-3D**](https://github.com/HTL2910/Dem-Lang-Cao-PropHunt-3D) | `JavaScript` | `2026-11-29` | 0 | Dem Lang Cao 3D - Online Prop Hunt (Zero-dep Node.js WebSocket + Three.js Web + Unity… |
| [**ChibiGame**](https://github.com/HTL2910/ChibiGame) | `C#` | `2026-11-28` | 0 | 3 Gio Sang Roi, Ngu Di! (Just Sleep Already!) - 3D Chibi Insomnia Survival in Unity 6… |
| [**FPS-Zombie-Suong-Mu**](https://github.com/HTL2910/FPS-Zombie-Suong-Mu) | `JavaScript` | `2026-11-22` | 0 | FPS Zombie Sương Mù v6.5 — 3D WebGL/Three.js Survival Horror FPS in Ha Don Village… |
| [**Dungeon-Survivor-3D**](https://github.com/HTL2910/Dungeon-Survivor-3D) | `JavaScript` | `2026-11-22` | 0 | Dungeon Survivor 3D — WebGL/Three.js Action Survivor with 26 A-Z VFX skills, 6 heroes… |
| [**Wocel**](https://github.com/HTL2910/Wocel) | `C#` | `2026-10-08` | 0 | - |
| [**Echo-of-the-Void**](https://github.com/HTL2910/Echo-of-the-Void) | `C#` | `2026-09-26` | 0 | Echo of the Void là tựa game 2D Precision-Platformer kết hợp Metroidvania nhịp độ… |
| [**education**](https://github.com/HTL2910/education) | `C#` | `2025-12-20` | 1 | unity 3d |
| [**Environmental-Education**](https://github.com/HTL2910/Environmental-Education) | `C#` | `2025-12-20` | 1 | Environmental Education Unity Game |
| [**Farm**](https://github.com/HTL2910/Farm) | `C#` | `2025-09-07` | 0 | Farming game made in Unity |
| [**SaveDataUnity**](https://github.com/HTL2910/SaveDataUnity) | `ShaderLab` | `2025-08-23` | 0 | Use Asset Bundles and addressable |
| [**Voice_Game**](https://github.com/HTL2910/Voice_Game) | `C#` | `2025-08-03` | 0 | use voice to play game |
| [**photon_Game**](https://github.com/HTL2910/photon_Game) | `C#` | `2025-08-03` | 0 | Photon Game Unity |
| [**Whisper-For-Unity**](https://github.com/HTL2910/Whisper-For-Unity) | `-` | `2025-07-22` | 0 | Use Whisper for Unity and select Model |
| [**TestBuildingSystem**](https://github.com/HTL2910/TestBuildingSystem) | `C#` | `2025-07-09` | 0 | testBuilding System - use System Surival |
| [**JellyField**](https://github.com/HTL2910/JellyField) | `ShaderLab` | `2025-05-25` | 0 | unity clone test Jelly-Field |
| [**Infinity-Ball**](https://github.com/HTL2910/Infinity-Ball) | `ShaderLab` | `2025-05-17` | 0 | unity beginer |
| [**URP_Game**](https://github.com/HTL2910/URP_Game) | `ShaderLab` | `2024-12-15` | 0 | Use for URP Project Test |
| [**Game-Developer-3D**](https://github.com/HTL2910/Game-Developer-3D) | `-` | `2024-12-02` | 0 | Udemy Course |
| [**Color-Maze-Adventure**](https://github.com/HTL2910/Color-Maze-Adventure) | `ShaderLab` | `2024-11-20` | 0 | Unity Game Color Maze Adventure |
| [**Game-Do_Vui**](https://github.com/HTL2910/Game-Do_Vui) | `ShaderLab` | `2024-08-26` | 0 | unity game 2D |
| [**UnityLearning**](https://github.com/HTL2910/UnityLearning) | `Mathematica` | `2024-08-04` | 0 | https://learn.unity.com/ed-pd/course/teach-unity |
| [**Casual-Game**](https://github.com/HTL2910/Casual-Game) | `ShaderLab` | `2024-07-26` | 0 | unity |
| [**BanMayBay2D**](https://github.com/HTL2910/BanMayBay2D) | `C#` | `2024-03-17` | 0 | 2D unity Basic |

## 🤖 AI / ML (15)

| Repo | Language | Updated | Stars | Description |
|------|----------|---------|------:|-------------|
| [**know-you-in-Github**](https://github.com/HTL2910/know-you-in-Github) | `JavaScript` | `2026-12-11` | 0 | AI Agent Skill & zero-dependency CLI to analyze GitHub profiles, score repositories by… |
| [**viral-video-skills**](https://github.com/HTL2910/viral-video-skills) | `-` | `2026-12-11` | 0 | Standardized AI-video-remake skill playbooks distilled from viral video analysis |
| [**OCR-Text-In-Vcam**](https://github.com/HTL2910/OCR-Text-In-Vcam) | `Python` | `2026-11-26` | 0 | Real-time Windows screen OCR (Vietnamese + English ONNX) with timestamped file logging |
| [**muse-3-vn-realtime-voice-agent**](https://github.com/HTL2910/muse-3-vn-realtime-voice-agent) | `Python` | `2026-11-22` | 0 | MuseAssistantTeam #3: vn-realtime-voice-agent — AI trợ lý giọng nói realtime trả lời… |
| [**muse-1-vn-address-autofill**](https://github.com/HTL2910/muse-1-vn-address-autofill) | `Python` | `2026-11-22` | 0 | Muse Company · nhiệm vụ #1: tôi có một bài toán như này : một cửa hàng bán đồ tiêu… |
| [**muse-2-multi-account-video-stats**](https://github.com/HTL2910/muse-2-multi-account-video-stats) | `Python` | `2026-11-22` | 0 | MuseAssistantTeam · #2: multi-account-video-stats — hệ thống quản lý account facebook… |
| [**AWS-AI-chatbot**](https://github.com/HTL2910/AWS-AI-chatbot) | `TypeScript` | `2026-11-04` | 0 | SafeGraph AI - VS Code AI coding assistant with Amazon Bedrock integration, local… |
| [**hypit**](https://github.com/HTL2910/hypit) | `-` | `2026-10-05` | 0 | Clone any viral video with AI agents. Not just a script, the whole workflow: swap the… |
| [**Full-Stack-Data-Science---Machine-Learning-BootCamp-Course**](https://github.com/HTL2910/Full-Stack-Data-Science---Machine-Learning-BootCamp-Course) | `Jupyter Notebook` | `2026-09-25` | 0 | Learn Udemy Full Stack Data Science & Machine Learning BootCamp Course |
| [**shorts**](https://github.com/HTL2910/shorts) | `Python` | `2026-09-10` | 0 | 🎥 AI Youtube Shorts video generator using Gemini API for images, voiceovers, music.… |
| [**Interview-Project**](https://github.com/HTL2910/Interview-Project) | `Python` | `2026-07-30` | 0 | Interview Job test |
| [**Chay-Code**](https://github.com/HTL2910/Chay-Code) | `Python` | `2025-08-29` | 0 | Chay code |
| [**Web-Scraping_Web-Crawling**](https://github.com/HTL2910/Web-Scraping_Web-Crawling) | `Python` | `2025-02-14` | 1 | Use Python 3, Selenium, BeautifulSoup and Chromium |
| [**OpenCV-with-Python**](https://github.com/HTL2910/OpenCV-with-Python) | `Python` | `2024-11-13` | 0 | OpenCV with Python:Recognition,Detection |
| [**Graph-based-recommend-system-using-GNN**](https://github.com/HTL2910/Graph-based-recommend-system-using-GNN) | `Jupyter Notebook` | `2024-07-26` | 0 | Đồ án tốt nghiệp |

## 🌐 Web / Frontend (10)

| Repo | Language | Updated | Stars | Description |
|------|----------|---------|------:|-------------|
| [**ownX**](https://github.com/HTL2910/ownX) | `JavaScript` | `2026-12-21` | 0 | Build Your Own X - Vietnamese visual learning labs, interactive mind map & knowledge hub |
| [**doc-lookup-mcp**](https://github.com/HTL2910/doc-lookup-mcp) | `Python` | `2026-12-15` | 0 | Read-only MCP server (Python) to search and read a local folder of Markdown, text and… |
| [**crawler-Shoppe**](https://github.com/HTL2910/crawler-Shoppe) | `JavaScript` | `2026-12-11` | 0 | Shopee product crawler browser extension |
| [**Know-profile-github**](https://github.com/HTL2910/Know-profile-github) | `JavaScript` | `2026-12-08` | 1 | - |
| [**github-repos-dashboard**](https://github.com/HTL2910/github-repos-dashboard) | `Python` | `2026-11-27` | 1 | Automated overview & manager for all personal GitHub repositories. Helps the owner and… |
| [**social-flow-extension**](https://github.com/HTL2910/social-flow-extension) | `JavaScript` | `2026-11-26` | 0 | Social Flow - Chrome/Edge extension for automated page scrolling and configurable… |
| [**shopee-category-crawler**](https://github.com/HTL2910/shopee-category-crawler) | `JavaScript` | `2026-11-26` | 0 | Chrome extension to crawl multiple Shopee categories with pagination, saved progress… |
| [**page-harvest**](https://github.com/HTL2910/page-harvest) | `JavaScript` | `2026-11-26` | 0 | Page Harvest - Chrome/Edge extension to select repeating web items or tables and… |
| [**bang-cards-deck**](https://github.com/HTL2910/bang-cards-deck) | `TypeScript` | `2026-11-01` | 0 | - |
| [**JavaScript-Project**](https://github.com/HTL2910/JavaScript-Project) | `HTML` | `2025-02-17` | 0 | Learn JavaScript |

## 📁 Other (5)

| Repo | Language | Updated | Stars | Description |
|------|----------|---------|------:|-------------|
| [**build-your-own-x**](https://github.com/HTL2910/build-your-own-x) | `-` | `2026-12-16` | 0 | Master programming by recreating your favorite technologies from scratch. |
| [**unkernel**](https://github.com/HTL2910/unkernel) | `-` | `2026-12-12` | 0 | A real Linux kernel, compiled to WebAssembly. It boots to a shell in less than a second. |
| [**wasmdroid**](https://github.com/HTL2910/wasmdroid) | `-` | `2026-12-12` | 0 | 📱 Android 17 (LineageOS 24) running entirely in a browser tab, on a real Linux kernel… |
| [**HTL2910**](https://github.com/HTL2910/HTL2910) | `-` | `2026-11-10` | 0 | Config files for my GitHub profile. |
| [**Power-BI**](https://github.com/HTL2910/Power-BI) | `-` | `2024-08-21` | 0 | Hoc Power BI |

---

<a id="setup-guide"></a>
<details>
<summary><strong>🚀 Detailed Setup Guide (for forked users)</strong></summary>

> **Note for forked users**: Always use the **Actions** and **Settings** tabs at the top of **your own fork** (never click links inside someone else's repo before running your own workflow). Running **Update Repos Dashboard** on your fork uses `${{ github.repository_owner }}`, so it automatically targets your account (`<your-username>`) and never the upstream repository.

### 1. Enable GitHub Actions on your fork

1. On **your fork's top bar**, open the **Actions** tab and click **I understand my workflows, go ahead and enable them**
2. Confirm **Update Repos Dashboard** ([.github/workflows/update-dashboard.yml](.github/workflows/update-dashboard.yml)) is enabled in the left sidebar

### 2. Enable GitHub Pages (before first run)

1. On **your fork's top bar**, open **Settings → Pages** and under **Build and deployment**, select Source: **GitHub Actions**
2. The `Deploy to GitHub Pages` workflow packages only `index.html` and `data/dashboard.json` into `_site/` (never exposing `scripts/` or `README.md`)

### 3. (Optional) Enable Private Repos & Profile README Sync

Skip this step if you only want a public repos dashboard. To include private repos (name + purpose only) and auto-update your GitHub profile:

1. **Create your profile repo** (if you don't have one yet): [![Create Profile Repo](https://img.shields.io/badge/Create_Profile_Repo-purple?style=for-the-badge)](https://github.com/new?description=GitHub%20Profile%20README&visibility=public)
   - Repository name must match **your exact GitHub username** · Visibility: **Public**
2. **Create a Classic PAT**: [![Get Token](https://img.shields.io/badge/Get_Token-orange?style=for-the-badge)](https://github.com/settings/tokens/new?scopes=repo&description=github-repos-dashboard)
   - Select **Generate new token (classic)**, check the **`repo`** scope, and copy the token
3. **Save it as a repo secret**: on **your fork's top bar**, open **Settings → Secrets and variables → Actions → New repository secret**
   - Name: `PERSONAL_ACCESS_TOKEN` · Value: paste your token

### 4. Run the dashboard workflow on your fork

1. On **your fork's top bar**, open **Actions → Update Repos Dashboard → Run workflow**
2. Because the workflow reads `${{ github.repository_owner }}`, it automatically updates **your** `README.md`, `data/dashboard.json`, and `<your-username>/<your-username>/README.md` (auto-detecting `main`/`master`), then triggers GitHub Pages deployment.

### 5. (Optional) Add Contribution Snake

The snake section is **automatically hidden** on your profile until the `output` branch exists (no broken image if skipped). To enable it:

1. In your profile repo (`<your-username>/<your-username>`), create `.github/workflows/snake.yml`:

```yaml
name: Generate Snake
on:
  schedule:
    - cron: "0 0 * * *"
  workflow_dispatch:
jobs:
  generate:
    runs-on: ubuntu-latest
    steps:
      - uses: Platane/snk@v3
        with:
          github_user_name: ${{ github.repository_owner }}
          outputs: |
            dist/github-contribution-grid-snake.svg
            dist/github-contribution-grid-snake-dark.svg?palette=github-dark
      - uses: crazy-max/ghaction-github-pages@v4
        with:
          target_branch: output
          build_dir: dist
        env:
          GITHUB_TOKEN: ${{ secrets.GITHUB_TOKEN }}
```

2. In your profile repo's **Actions** tab → run **Generate Snake**, then re-run **Update Repos Dashboard** on your fork.

</details>

*Generated automatically by `scripts/update_dashboard.py`. Run the workflow to refresh.*