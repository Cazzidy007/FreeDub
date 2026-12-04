# FreeDub by Cazzidy007

**Translate and dub videos for free on your PC.** Drop in a video in any language and get it back with a new voice, subtitles, and the background music kept.

![FreeDub](docs/screenshot.png)

**📖 New here? Read the [full step-by-step tutorial](TUTORIAL.md).**

It's the same setup I use for my channel, cleaned up so anyone can use it. Free and open source. Only have a phone? Use **[FreeDub-Phone](https://github.com/Cazzidy007/FreeDub-Phone)** instead.

---

## Install (one time, about 5 minutes)

1. Download **FreeDub-Windows.zip** from **[Releases](https://github.com/Cazzidy007/FreeDub/releases/latest)** (on the right side of this page).
2. Right-click the zip, choose **Extract All**, and open the folder.
3. Double-click **Install.bat**. It sets up everything it needs (Python, ffmpeg and the tools) and puts a **FreeDub** shortcut on your desktop.

If Windows says *"Windows protected your PC"*, click **More info → Run anyway**. That happens with any free tool that isn't from a big company.

## Your first dub (1 minute)

1. Open **FreeDub** from your desktop.
2. Click **＋ Add videos** (or drag videos onto the window).
3. On the right, pick the languages (for example **Chinese → English**) and a voice. Click **▶ Hear it** to listen first.
4. Press **Start ▶**.

The finished video lands in a **FreeDub output** folder next to your video. Click **▶ Play** on the card when it's done.

## Make it better with two free keys (recommended)

Everything works with no keys. These two free keys make it faster and much more natural:

| Key | What it does | Get it free |
|---|---|---|
| **Groq** | Speech to text: very accurate and much faster than running on your PC | [console.groq.com/keys](https://console.groq.com/keys) |
| **Gemini** | Translation that sounds like a real story, keeps your names, and does family-friendly mode | [aistudio.google.com/apikey](https://aistudio.google.com/apikey) |

In FreeDub, click **🔑 Services & keys**:
- under **Speech to text**, pick **Groq** and paste the key;
- under **Translation**, pick **Gemini** and paste the key;
- click **Save**.

Keys are saved only on your computer, in `freedub_settings.json`.

## What every setting does

| Setting | What it does |
|---|---|
| **What to make** | **Dubbed video**: new voice and subtitles. **Subtitles only**: keeps the original sound. **Just .srt**: only the subtitle file. |
| **Voice** | **Free (Edge)** works in 25+ languages with no key. Google Chirp 3 HD, ElevenLabs, OpenAI and custom voices need a key in Services & keys. |
| **Voice speed** | Makes the voice read faster or slower. |
| **When the new voice runs long** | **Slow the video**: the voice stays natural and only that moment of the video slows down, so every line starts with its scene. **Speed up voice**: the video keeps its exact length. |
| **Video speed** | Plays the whole finished video faster. 1.10x is a nice snappy pace. |
| **Background sound** | **Keep music** removes the original voices and keeps music and sound effects (needs Install-Music-Remover.bat). **Original, quiet** keeps the original sound under the new voice. **Voice only** has no background. |
| **Subtitles on the video** | Burns subtitles in. Set the size and the height on screen. |
| **Smaller file (720p)** | Faster to upload, perfect for TikTok and Shorts. |
| **Your logo** | Puts *your own* logo in a corner. |
| **Family-friendly** | Tones down adult jokes, swearing and gore so videos stay safe on TikTok and YouTube. Needs an AI translator like Gemini. |
| **Let me check the translation** | Shows every line before any voice is made, so you can fix names or anything odd. |
| **Names** | One per line, like `Lin Xiaoxi = Lucy`. The same name every time, in every video. |
| **Videos at once** | Works on several videos side by side. 2 is a good start. |

**Each video card** can also have its own subtitles, background and voice. If `story_en.srt` sits next to `story.mp4`, FreeDub uses it and skips speech to text and translation.

## My settings (how I make my videos)

- **Speech to text:** Groq. **Translation:** Gemini, with family-friendly mode and my character names.
- **Voice:** Google Chirp 3 HD, one voice per story (pick it on the card). Edge is great if you don't want a key.
- **Slow the video** and **video speed 1.10x**.
- **Keep music** and **720p**.
- **Let me check the translation** turned on for new stories.

## Keep the background music (optional)

Double-click **Install-Music-Remover.bat**. It's a big download. With an NVIDIA graphics card it's fast; without one it works, but it takes a while.

## If something goes wrong

- **Click "Details" at the bottom** to see what happened.
- **"ffmpeg wasn't found":** run Install.bat again.
- **The first dub is slow to start:** free Whisper downloads its speech model once (about 500 MB). A free Groq key skips that.
- **"Check Services & keys":** the key is wrong, or that service isn't turned on in your account.
- **Stopped halfway?** Press Start again and it continues where it stopped. Nothing paid is redone.

## Use it fairly

Only dub videos you have the rights to use: your own, licensed, or with the creator's permission. FreeDub uses stock voices and has no voice cloning, on purpose.

## For developers

```bash
pip install -r requirements.txt
python FreeDub.pyw                                   # the app
python -m freedub video.mp4 --to English             # command line
python -m freedub --help
```

`freedub/` is the engine (speech to text, translation, voices, timing, ffmpeg). `freedub_app/` is the window. Everything slow or paid is cached in `<video>_work`, so a rerun only redoes what changed.

Built on [faster-whisper](https://github.com/SYSTRAN/faster-whisper), [edge-tts](https://github.com/rany2/edge-tts), [Demucs](https://github.com/facebookresearch/demucs), [CustomTkinter](https://github.com/TomSchimansky/CustomTkinter) and [ffmpeg](https://ffmpeg.org).

## License

MIT. Free to use, change and share. **FreeDub by Cazzidy007.**
