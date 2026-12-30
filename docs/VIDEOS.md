# Videos on topic pages

Topic pages show YouTube videos in YouTube's own embedded player (`youtube-nocookie.com`, loaded only when the
learner presses play). Nothing is downloaded or re-hosted. Lists: `content-src/roadmaps/<track>/videos.py`
(new tracks) and `media.py` (Python, AI/ML). `lang="hi"` marks a video spoken in Hindi; Hindi learners see those first.

## How a video gets in
1. Found on the original creator's or conference's own channel (no re-uploads, nothing made for kids).
2. Checked with YouTube's oEmbed endpoint
   (`https://www.youtube.com/oembed?url=https://www.youtube.com/watch?v=<id>&format=json`).
   An error there (401) means the owner has turned embedding off, so the video is left out.
3. Title and channel are copied from oEmbed and shown on the card, with an "Open on YouTube" link.
4. Long videos play only the part that teaches the topic. Clip times live in `content-src/roadmaps/clips.py`,
   taken from the creator's chapters, or from YouTube's chapter list and transcript where the creator gave none
   (read 2026-12-30). A short video, or one wholly about its topic, plays whole. Nobody has watched every clip yet,
   so fix any that start or stop in the wrong place.

## Rules from YouTube's developer policies that this site must keep
Source: https://developers.google.com/youtube/terms/developer-policies (read 2026-12-24).
- **III.F.3.a:** don't charge users to watch content in an embedded YouTube player. So when paid plans come,
  videos stay visible to free users; never put a topic's videos behind the paywall.
- **III.F.3.b:** nothing but the play button may stand between the learner and the video (no "subscribe to watch").
- **III.I.6 / III.I.4:** don't change, cover or block any part of the player, and don't remove its links.
- **III.G.1.c:** don't sell ads placed on or inside the player.
- **III.E.4.j:** check the "made for kids" status of each embedded video (programming tutorials here aren't).

## Keeping the list healthy
Owners can later delete a video or turn embedding off. Re-run the oEmbed check on every id before a release,
and remove any that fail. If an owner asks for their video to be removed, remove it.
