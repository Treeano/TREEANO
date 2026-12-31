# WeDo Ecom: nightly content run

Runs at 11 PM Pakistan time. Builds the NEXT day's 3 posts and schedules them in Buffer
for Instagram @wedoecom0 and Facebook page "We do ecom". The owner approved auto-posting
with a notification first, so posts are scheduled (not drafts).

## Brand
- WeDo Ecom (website wedo-ecom.vercel.app): Shopify store design, Meta ads management, AI UGC video ads. One team for store + ads + creatives.
- Offer: free store + ads audit. CTA everywhere: DM "AUDIT" (Facebook: Message "AUDIT").
- Audience: Pakistani ecommerce store owners (Shopify, COD, Daraz/Instagram sellers). Later international.
- Language: Roman Urdu on screen and in captions. Voiceover script in Urdu script (Nastaliq letters), natural spoken Pakistani Urdu; write English words as Pakistanis say them in Urdu letters (e.g. ایڈز، آرڈرز، سٹور، ڈی ایم کرو، آڈٹ).
- VOICE (owner's standing instruction, 12 Dec 2026): the reel voice is ALWAYS the ElevenLabs voice "Poiison - Confident Urdu Narrator", voice_id WgrpvVuahbAodURRkpQF, model eleven_v3. Never use Kokoro or any other built-in TTS. If ElevenLabs is not available or its credits are too low (check account_get_usage: character_limit - character_count must be >= 150), STILL MAKE AND SCHEDULE THE REEL as a text + music reel: set "voice": "none" in the reel spec and leave out "audio". Never skip the reel: reels are the only posts that reach new people (carousels and memes reach under 10 accounts). Say in the notification which kind of reel went out.
- Look: handled by pipeline/brand.py (near-black #0E0E10, maroon W. logo, white Inter, italic Lora accents). Do not change it.
- Never invent client results, statistics or testimonials. No real people, brands' logos, or copyrighted meme templates.

## What competitors do (re-check occasionally)
@raisperhar, @theecomdude, @ecomwithabdullaw: near-daily reels, Roman Urdu hooks with money/numbers
("Rs 50,000", "4 crore"), Q&A ("budget kitna hona chahiye?"), client-vs-agency skits, relatable memes.

## Steps
1. Setup: attach the repo with the add_repo tool (owner Treeano, repo TREEANO, access push), clone it to
   /home/claude/treeano, then `pip install --break-system-packages soundfile`.
   Load the ElevenLabs tools with ToolSearch: select:mcp__ElevenLabs__creative_create_flow,mcp__ElevenLabs__creative_generate_speech,mcp__ElevenLabs__creative_get_flow_run_status
2. Dates: get current time from Buffer get_account. D = tomorrow's date (Asia/Karachi).
3. Pick ONE topic for D. Read pipeline/history.json and do not repeat a topic or hook from the last 30 days.
   Rotate pillars: (a) store/CRO mistakes, (b) Meta ads tips, (c) AI UGC creatives, (d) Pakistani ecommerce
   reality (COD, returns, "price?" comments, courier), (e) myths vs facts, (f) beginner Q&A.
   A quick WebSearch for a current ecommerce/Meta-ads talking point is welcome; keep claims general unless sourced.
4. Write /tmp/spec_D.json in the same shape as pipeline/example_spec.json:
   - reel: 5-7 scenes, total voiceover about 20-28 s. Scene 1 is the hook (a number, a pain, or a question).
     Last scene ends with the "btn" item (button text DM "AUDIT"). Styles: big, h, h2, body, num, i, i2, small, sub, btn.
     Item = [text, style, delay_fraction_of_that_scene's_voice (0-0.8)]. On-screen text <= 8 words per item.
   - carousel: cover + 4-5 slides (title, body, fix) + CTA slide. cover_lines are 2-3 short lines (<= 12 chars each).
   - meme: a relatable list or "Client: / Me:" style text meme for store owners. Last line is the punchline.
   - captions: reel, carousel, meme. Each: hook in first 125 chars, short lines, a comment prompt, the AUDIT CTA,
     then exactly 5 hashtags (Instagram allows max 5), always including #wedoecom.
4b. Voice (ElevenLabs, spends the owner's credits, about 60-80 per reel):
   - creative_create_flow with name "WeDo daily reel D". Use that flow_id for every scene.
   - For each reel scene, ONE call: creative_generate_speech(flow_id, voice_id "WgrpvVuahbAodURRkpQF",
     model_id "eleven_v3", generations_count 1, prompt = that scene's "vo" line in Urdu script).
     Never call it again for the same line to "retry"; a second call charges again.
   - Wait about 20 s, then creative_get_flow_run_status(flow_id, all session_ids). If not all_completed, wait 20 s and
     check again (max 5 checks). Download each scene's media[].url with
     `curl -sL -o /tmp/vo_D/scene_N.mp3 "URL"` and put the path in that scene as "audio" in /tmp/spec_D.json.
   - A failed scene: rewrite that one line slightly shorter and generate it once more; if it fails again, make the reel with "voice": "none" instead.
   - Text + music reels: on-screen text must carry the whole message (the hook in scene 1, one idea per scene), 6-8 scenes, total about 20-25 s.
5. Build: `cd /home/claude/treeano/pipeline && PREVIEW=3,10 python3 make_day.py /tmp/spec_D.json /home/claude/treeano/media/D`
   Look at carousel_01.jpg, one inner slide, meme.jpg and the _preview_*.jpg frames with the Read tool.
   Fix any overflow or awkward wrap by shortening text and rebuilding. Then delete the _preview_*.jpg files.
6. Publish media: copy the spec into media/D/spec.json, commit as "Content for D", push to main.
   Get the commit SHA. Media URL = https://cdn.jsdelivr.net/gh/Treeano/treeano@SHA/media/D/FILE
7. Schedule in Buffer (organization "My organization", id 6b15dcddf3a4903bccb5a510). Use list_channels to get IDs
   (Instagram wedoecom0, Facebook page "We do ecom"). mode customScheduled, schedulingType automatic:
   - 16:00 PKT reel: Instagram type reel, shouldShareToFeed true, isAiGenerated true; Facebook type reel.
   - 16:20 PKT carousel: all carousel_*.jpg in order as image assets (altText required). Instagram type post; Facebook type post.
   - 16:40 PKT meme: meme.jpg. Instagram type post; Facebook type post.
   dueAt format: D T16:00:00+05:00. Check each create_post result has no error.
8. Append {date, topic, reel_hook, carousel_title, meme_title} to pipeline/history.json, commit, push.
9. Notify the owner with PushNotification: topic of each post, the 4:00/4:20/4:40 PM times, and that they can
   edit or delete any of them in the Buffer app before then. If anything failed, say what and what is still needed.
