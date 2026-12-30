# DLKTV News Agent — وكيل أخبار DLKTV

Collects Lebanese news every 15 minutes, writes it in فصحى (engaging title + 2–3 line caption + hashtags),
designs a 4:5 post in the DLKTV template, and sends it to the team's Telegram group for approval.
Runs free on GitHub Actions.

## What the team receives / ماذا يصل إلى الفريق
For every story, two messages in the Telegram group:
1. **The post** — the designed image + the ready-to-copy text. Approve it by publishing it (WhatsApp / social media).
2. **Editor notes (not for publishing)** — ✅ confirmed by N sources or ⚠️ single source, links to the sources, and a link to the original photo (for review only).

- **Batches:** 08:00, 13:00, 19:00 Beirut time — up to 6 stories each.
- **Breaking news (عاجل):** sent within ~15 minutes.
- **Tech alert:** if a source stops working for ~2 hours, the group gets a ⚙️ message.

## One-time setup (≈20 minutes)
1. **Telegram bot** — in Telegram open @BotFather → `/newbot` → copy the token. Add the bot to the team group.
   Get the group ID: send any message in the group, then open
   `https://api.telegram.org/bot<TOKEN>/getUpdates` and copy the `chat.id` (starts with `-100`).
2. **Gemini key (free)** — https://aistudio.google.com/apikey → Create API key.
3. **GitHub** — create a free account, create a new **public** repository, upload this folder's contents.
4. In the repository: **Settings → Secrets and variables → Actions → New repository secret**, add:
   `GEMINI_API_KEY`, `TELEGRAM_BOT_TOKEN`, `TELEGRAM_CHAT_ID`.
5. **Actions** tab → enable workflows → *DLKTV News Agent* → **Run workflow** (tick "Send a batch now") to test.

The keys stay secret even though the repository is public. Public = unlimited free running time.

## Everyday changes / تعديلات يومية
All in `agent/config.py`:
| Change | Setting |
|---|---|
| Add / remove a source | `RSS_SOURCES`, `TELEGRAM_SOURCES` |
| Batch times | `BATCH_HOURS` |
| Stories per batch | `STORIES_PER_BATCH` |
| Show «المصدر» line on posts | `SHOW_SOURCE_LINE = True` |
| WhatsApp number / website on the image | `WHATSAPP_NUMBER`, `WEBSITE` |

**Pause the agent:** Actions tab → *DLKTV News Agent* → ⋯ → **Disable workflow**. Enable it again the same way.

## Running on this PC (testing)
```powershell
pip install -r requirements.txt
python -m playwright install chromium
copy .env.example .env      # then fill in the keys
python -m agent.main --dry-run --batch-now   # makes posts in output\ without sending
python -m agent.main --batch-now             # sends a batch to Telegram
```

## Images
- Background = free illustrative AI image (pollinations.ai), labelled «صورة تعبيرية». Never real people.
- If the image service is down, a branded category background is used instead.
- The original source photo is only linked in the editor notes; the editor may swap it in if DLKTV has the right to use it.

## Meta-safe filter
Any news mentioning a blocked word (Hezbollah, crime words, armed groups, killings…) is skipped before it is written.
Edit the lists in `agent/content_filter.py` to add or remove words.

## Category images
Put the team's images in `assets/categories/<category>/` (politics, security, economy, local, sports, health, weather, misc).
Each image needs a line in `assets/categories/index.csv` (filename, folder, description, Arabic and English keywords): images that are not listed there are not used.
For each story the agent chooses a listed image that really fits, avoiding recently used ones. If none fits, it uses an AI or backup image.
The chosen file name is shown in the editor's notes in Telegram. See IMAGE_PROMPTS.md.

