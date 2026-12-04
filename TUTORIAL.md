# FreeDub by Cazzidy007: the full tutorial

This guide takes you from zero to your first dubbed video, then to the settings I use for my own channel. Follow it top to bottom the first time. Later, jump to the part you need.

**Contents**

1. [What you need](#1-what-you-need)
2. [Download FreeDub](#2-download-freedub)
3. [Install it](#3-install-it)
4. [A quick tour of the window](#4-a-quick-tour-of-the-window)
5. [Your first dub, all free](#5-your-first-dub-all-free)
6. [Get two free keys (better and faster)](#6-get-two-free-keys-better-and-faster)
7. [Every setting explained](#7-every-setting-explained)
8. [Each video can have its own settings](#8-each-video-can-have-its-own-settings)
9. [Dubbing many videos at once](#9-dubbing-many-videos-at-once)
10. [Keep the background music](#10-keep-the-background-music)
11. [Better voices](#11-better-voices)
12. [My recipe for TikTok](#12-my-recipe-for-tiktok)
13. [What FreeDub makes](#13-what-freedub-makes)
14. [Problems and fixes](#14-problems-and-fixes)
15. [Updating](#15-updating)

---

## 1. What you need

- **A Windows 10 or 11 PC.** Any normal laptop works. An NVIDIA graphics card makes some steps faster, but you don't need one.
- **Internet.**
- **About 5 GB of free space** for FreeDub, its tools and your videos.
- **A video you have the rights to use**: your own, licensed, or one the creator lets you use.

No payment and no account are needed. Two free keys (section 6) make the results noticeably better.

## 2. Download FreeDub

1. Open **github.com/Cazzidy007/FreeDub**.
2. On the right side, under **Releases**, click the latest version.
3. Click **FreeDub-Windows.zip** to download it.
4. Open your **Downloads** folder, right-click **FreeDub-Windows.zip**, and choose **Extract All → Extract**.
5. Move the new **FreeDub** folder somewhere you'll keep it, like **Documents**. Don't run it from inside the zip.

## 3. Install it

1. Open the **FreeDub** folder and double-click **Install.bat**.
2. If Windows shows *"Windows protected your PC"*, click **More info → Run anyway**. Windows shows this for any free tool that isn't from a big company.
3. A black window opens and does four things by itself:
   - **[1/4]** installs Python if you don't have it;
   - **[2/4]** makes a private folder so FreeDub doesn't touch anything else on your PC;
   - **[3/4]** installs the speech, voice and window tools;
   - **[4/4]** downloads ffmpeg, the video engine.
4. When it says **Done!**, press any key. You now have a **FreeDub** shortcut on your desktop.

It takes about 5 minutes and you only do it once.

## 4. A quick tour of the window

Open **FreeDub** from your desktop.

- **Left: Your videos.** Every video you add becomes a card with a preview, its length and its own progress bar.
- **Right: Settings.** Languages, voice, timing, sound, subtitles and translation. Your choices are remembered next time.
- **Bottom: Start.** The big **Start ▶** button, a **Stop** button, overall progress, and **Details** for the full log.
- **Top right:** **🔑 Services & keys** for the free keys, **❓ Help** for this page, and a light/dark switch.

## 5. Your first dub, all free

1. Click **＋ Add videos** and pick your video. You can also drag videos straight onto the window.
2. Under **What to make**, keep **Dubbed video**.
3. Under **Languages**, set the original language on the left (or leave **Auto-detect**) and the new language on the right, for example **Chinese → English**.
4. Under **Voice**, keep **Free (Edge)**. Pick **Male** or **Female**, then click **▶ Hear it** to listen. Try a few voices from the list and keep the one you like.
5. Press **Start ▶**.

The card tells you what's happening:
- **turning speech into text:** it listens to the video and writes down every line;
- **translating:** it turns each line into your language;
- **voiced 40/120:** it reads each line out in the new voice;
- **placing lines / building the video:** it puts the voice on the picture, adds subtitles and saves the video.

When the card says **Done ✓**, click **▶ Play** to watch it, or **📁 Folder** to see the files.

> The very first time, free Whisper downloads its speech model (about 500 MB), so it starts slowly. A free Groq key (next section) skips that and is much faster.

## 6. Get two free keys (better and faster)

You don't need these, but they make a big difference:

| Key | What it improves |
|---|---|
| **Groq** | Speech to text. Far more accurate than the free PC model, and done in seconds. |
| **Gemini** | Translation. It sounds like a real story, keeps your character names, and can make videos family-friendly. |

### Groq (speech to text)
1. Go to **console.groq.com/keys** and sign in (Google sign-in works).
2. Click **Create API Key**, give it any name, and click **Submit**.
3. Click **Copy**. Keep this key private: it's like a password.

### Gemini (translation)
1. Go to **aistudio.google.com/apikey** and sign in with your Google account.
2. Click **Create API key**. If it asks, pick or create a project.
3. Click **Copy**.

### Put them in FreeDub
1. Click **🔑 Services & keys** at the top.
2. In the **Speech to text** tab, choose **Groq** and paste your Groq key.
3. In the **Translation** tab, choose **Gemini** and paste your Gemini key.
4. Click **Save**.

The settings panel now shows **Speech to text: Groq** and **Translation: Gemini**. Your keys are saved only on your computer, in `freedub_settings.json`.

> **Recording a tutorial yourself?** Never click **Show** on a key while recording.

### Pick a model (optional)
Each service has a **Model** box under the key. **Automatic** or the first choice is the best free option, so most people never touch it. The line under the box says what each model is good at.

| Service | Models worth knowing |
|---|---|
| Whisper on this PC | **Automatic** picks large-v3-turbo with an NVIDIA card and small without. On a weak PC choose **base** or **small**. |
| Groq speech to text | **whisper-large-v3** is the most accurate. **whisper-large-v3-turbo** is faster. Both free. |
| Gemini | **Automatic** uses the newest free Flash and switches to Flash-Lite if Google retires a model or your daily limit runs out. |
| Groq translation | **llama-3.3-70b-versatile** is a good all-rounder. **moonshotai/kimi-k2-instruct-0905** and **qwen/qwen3-32b** are strong with Chinese. All free. |
| OpenRouter | Models ending in **:free** cost nothing. **deepseek/deepseek-v4-flash:free** is great with Chinese. |

Companies rename and retire models often. If a model stops working, click **↻ Load list from my key**: FreeDub asks the service for its current models and fills the list. You can also type any model name yourself.

## 7. Every setting explained

### What to make
- **Dubbed video:** a new voice, subtitles, and the background sound you choose.
- **Subtitles only:** the original sound stays, with translated subtitles drawn on.
- **Just .srt:** only the subtitle files, to use in CapCut or any editor.

### Languages
- **Left** is the language spoken in the video; **Auto-detect** works most of the time.
- **Right** is the language you want: 25 languages including English, Spanish, Portuguese, Hindi, Indonesian, Arabic, French and Vietnamese.

### Voice
- **Engine:** **Free (Edge)** needs no key. **Google** (Chirp 3 HD), **ElevenLabs**, **OpenAI** and **Custom** need a key; see section 11.
- **Male / Female** and the **voice list.** Click **▶ Hear it** before you commit.
- **Speed slider:** makes the voice read faster or slower. **+0%** is natural; **+10%** sounds snappier.

### When the new voice runs long
A translation is often longer than the original line.
- **Slow the video** (recommended): the voice stays natural, and just that moment of the video plays a little slower, so every line starts exactly with its scene.
- **Speed up voice:** the video keeps its exact length and the voice speeds up where it has to.

### Video speed
Plays the whole finished video faster: picture, voice and music together. **1.10x** feels snappy without sounding rushed.

### Background sound
- **Keep music:** removes the original voices and keeps the music and sound effects. Needs section 10.
- **Original, quiet:** the original sound stays quietly under the new voice.
- **Voice only:** no background.
- **Volume** sets how loud the background is.

### Subtitles and look
- **Subtitles on the video:** draws the subtitles onto the picture. **Size** and **Height** set how big they are and where they sit.
- **Smaller file (720p):** faster uploads, and plenty for TikTok, Reels and Shorts.
- **Add your logo:** puts **your own** logo in a corner you choose. A PNG with a transparent background looks best.

### Translation
- **Family-friendly:** tones down adult jokes, swearing and gore, so videos stay safe for TikTok and YouTube monetization. Needs an AI translator like Gemini.
- **Let me check the translation before voicing:** opens a window with every line (the original above, your language below) so you can fix names or awkward lines before any voice is made. Press **Continue to voice ✓** when you're happy.
- **Names:** one per line, like `Lin Xiaoxi = Lucy`. The same name every time, in every video.

### Output
- **Folder:** by default a **FreeDub output** folder next to each video. Click it to choose another place.
- **Videos at once:** how many videos are worked on side by side (see section 9).

## 8. Each video can have its own settings

Every card has three small menus:
- **Subtitles:**
  - **make them** (automatic);
  - **Use story_eng.srt** when a subtitle file with the same name sits next to the video. FreeDub then skips speech to text and translation and uses yours, word for word;
  - **Choose a file...**
- **Background:** as settings, keep music, original sound, voice only, or **Choose a music file...** for your own track.
- **Voice:** as settings, or a different voice just for this video. Handy when every story has its own narrator.

## 9. Dubbing many videos at once

1. Add as many videos as you like.
2. Under **Videos at once**, pick **2** (or **3** on a strong PC).
3. Press **Start ▶**.

While one video is being built, the next is already being voiced, so a batch finishes much sooner. The results are exactly the same as doing them one by one.

**Stop** is safe: press **Start** again later and it continues where it stopped. Nothing you already paid for (voices, translations) is redone.

## 10. Keep the background music

1. Close FreeDub.
2. In the FreeDub folder, double-click **Install-Music-Remover.bat**. It's a big download: about 2.5 GB with an NVIDIA card, about 300 MB without.
3. Open FreeDub and choose **Background sound → Keep music**.

With an NVIDIA card it takes a minute or two per video. Without one it works, but a 25 minute video can take 20 minutes or more.

## 11. Better voices

| Voice engine | Cost | How to set it up |
|---|---|---|
| **Free (Edge)** | Free | Nothing to do. |
| **Google Chirp 3 HD** (what I use) | 1 million characters free each month (roughly 20 long videos), then paid | See the steps below. |
| **ElevenLabs** | Paid plans | Copy your API key at elevenlabs.io → Settings → API Keys. Paste it in **Services & keys → Voices → ElevenLabs**. Then pick **ElevenLabs** in the main window and paste a voice ID from your ElevenLabs voice library into the voice box. |
| **OpenAI** | Paid | Copy a key from platform.openai.com/api-keys and paste it in **Services & keys → Voices → OpenAI**. |

**Google Chirp 3 HD setup:**
1. Go to **console.cloud.google.com** and create a project. Google asks for a card to turn on billing, but the first million characters each month are free.
2. Search for **Cloud Text-to-Speech API** and click **Enable**.
3. Go to **APIs & Services → Credentials → Create credentials → API key**, then copy the key.
4. In FreeDub, paste it in **Services & keys → Voices → Google Chirp 3 HD**.
5. Pick **Google** in the main window and choose a voice.

## 12. My recipe for TikTok

These are the settings I use for my own videos:

| Setting | My choice |
|---|---|
| Speech to text | **Groq** |
| Translation | **Gemini**, with **Family-friendly** on and my character **Names** filled in |
| Check the translation | **On** for a new story |
| Voice | **Google Chirp 3 HD**, one voice per story, set on the card (Edge works great if you don't want a key) |
| When the voice runs long | **Slow the video** |
| Video speed | **1.10x** |
| Background | **Keep music** |
| Subtitles | **On**, size about 13 |
| File | **720p** |
| Logo | My own, top right |

## 13. What FreeDub makes

For a video called `story.mp4` dubbed into English, the **FreeDub output** folder gets:

| File | What it is |
|---|---|
| `story_en.mp4` | The finished video |
| `story_en.srt` | The English subtitles |
| `story_en_timed.srt` | The English subtitles timed to the new voice, for CapCut or YouTube |
| `story_zh.srt` | What was said in the original language |
| `story_work` folder | FreeDub's saved progress. Keep it to make a new version quickly (for example with another voice); delete it when you're done to save space. |

## 14. Problems and fixes

| Problem | Fix |
|---|---|
| "Windows protected your PC" | Click **More info → Run anyway**. |
| "ffmpeg wasn't found" | Run **Install.bat** again. |
| Install.bat says Python couldn't be installed | Install Python from **python.org/downloads** (tick **Add python.exe to PATH**), then run Install.bat again. |
| The first dub takes ages to start | Free Whisper is downloading its model once. Or use a free Groq key. |
| "model not found" or "decommissioned" | The company retired that model. **Services & keys** → **↻ Load list from my key** → pick a current one, or choose **Automatic**. |
| "Check Services & keys" | The key is wrong or has a typo, or that service isn't turned on in your account (for Google voices, the Text-to-Speech API must be enabled). |
| Family-friendly does nothing | It needs an AI translator. Pick **Gemini** in Services & keys. |
| The voice is too fast or slow | Move the voice **speed** slider, or change **Video speed**. |
| A video failed | Click **Details** at the bottom to read why, fix it, then press **Start** again. It continues where it stopped. |
| Anything else | Open an issue on the GitHub page with what **Details** shows. Never paste your keys. |

## 15. Updating

Download the newest **FreeDub-Windows.zip** from Releases and extract it to a new folder. Copy your `freedub_settings.json` from the old folder into the new one so your keys and settings come with you, then run **Install.bat** once.

---

**FreeDub by Cazzidy007.** Free and open source (MIT). Only dub videos you have the rights to use.
