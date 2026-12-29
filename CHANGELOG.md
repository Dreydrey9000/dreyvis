# Changelog

## [2026-12-28] Voice: stop leftover voice helpers piling up
### Fixed
- A Kokoro worker that took longer than 5 minutes to load, answered wrongly or was interrupted while loading was never closed. Each one keeps about 1GB, and 14 were running at once, which filled memory and pushed the Mac deep into swap. It is now closed as soon as its load fails.
- Another AI's answer (`ask_model`) reached the brain as if it were Dreyvis's own words. It now arrives in the same untrusted block as web pages and texts, so an instruction hidden in it is content to report, not an order.
- The current persona file is now in the list of shipped versions, so an unedited copy keeps getting updates.
- The 11 tests that had been failing on GitHub since the 2026-11-21 release.

## [2026-11-21] Voice: still thinking line
### Added
- Timer line (`JAX_STILL_THINKING=1`, threshold `JAX_STILL_THINKING_SEC`, default 8): a voice turn that has said nothing after 8 seconds and used no tool gets one pre-rendered line ("Still thinking, sir." and two variants) plus status `searching` with label "Still thinking". Covers slow brain replies and provider outages, which were silent for up to 4 minutes. One per turn, never with the holding line, cancelled by a hush, never sent to the brain.
- Test-only switch: a turn containing "slow brain test" is held silent for the seconds in `data/test_brain_delay_sec`, only while that file exists. Used to prove the line live, then removed.
### Fixed
- A brain turn that Hermes ends with an error (provider failed after its retries) was silent. Jax now says "Sorry, sir, I can't reach my brain right now." The same line replaces "My language systems returned an error, sir. Check the server log."

## [2026-11-21] Voice speed
### Changed
- A long first sentence is voiced opening clause first (`JARVIS_FAST_FIRST_AUDIO=1`), because the local voice takes as long as the text is long. Brain first word to first sound went from about 2.0s to about 1.0s.
- The Hermes brain can roll its voice thread (`HERMES_VOICE_THREAD=rolling`): a new small thread after 30 quiet minutes or 60k tokens, with the last six exchanges carried as a recap. The old thread had reached 125k tokens a turn.
- The Hermes brain keeps one HTTP connection open instead of building a new client per turn (about 0.18s a turn).
- The 0.6s first-line hold is skipped for the Hermes brain, which never reports tool calls, so the hold was silence for nothing.
### Added
- Holding line (`JAX_HOLDING_LINE=1`): when the Hermes brain starts a tool before saying anything, Jax says one short pre-rendered line ("One moment, sir."), so a 12 to 37 second lookup is not silent. Never on direct answers, one per turn, cancelled by a hush, never sent to the brain, skipped by "say that again".
- New `/ws/voice` status `{"type":"status","state":"searching","label":"Searching memory"}` when a lookup starts, so the apps can show a searching animation. The web orb ignores it.
- Log lines that split the wait: `latency:` now shows `to_voice`, plus `tts:` and `hermes turn:` lines.

## [2026-11-21] VPS lift
### Changed
- Nightly encrypted off-PC backup of the clone to Backblaze B2, so the PC is not the only copy once the VPS is cancelled.
- WSL memory limit set to 20 GB with cache hand-back; SearXNG moved to port 8898 because Hindsight owns 8888.
- All VPS apps, tunnels, runners and Jax moved into the WSL distro `vps` on the closet PC, so the VPS can be cancelled after a quiet week.
- Clone clock zone set to UTC and Docker DNS pinned, so schedules and container lookups behave like the VPS.
### Fixed
- OpenBot rebuilt from its git stash and Oct 26 backup: its worktree had been emptied on Nov 10 and it was running from memory.
- Jax's door to the Mac listens on port 20243, the port his job scripts use.

## [2026-11-21]
### Changed
- Jax's texting, memory and jobs now run on the closet PC (switched 2026-11-21, 4 minutes of downtime). The VPS copy is kept for rollback.

### Added
- The orb can use Hermes Jax as its brain (JAX_BRAIN=hermes, hermes_brain.py). The voice you talk to and the Jax you text are then the same assistant with the same memory. The claude CLI brain stays the default, so the Mac app is unchanged.
- Jax Desktop's orb now uses the real Hermes Jax through a private link from the PC (jax-brain-link), and opens over Tailscale on port 8340. Moving Jax's texting to the PC was tested and held: his jobs need files that only exist on the VPS.
- Nightly checked copy of Jax's memory to the PC (jax-home-copy timer).
- Move map (WAYFINDER-MAP.md) and overnight brief (SMART-BRIEF.md) for moving Jax from the VPS to the closet PC.

## [2026-11-20]
### Added
- Jax Desktop: the assistant can run on the closet PC as an always-on service. A Windows task named "Jax" starts jax_service.py at sign-in and re-checks every 5 minutes; the service restarts the server if it stops, and a JAX_OFF file turns it off. Listening uses whisper.cpp on the PC (ears_worker_cpp.py), because the Mac's mlx-whisper only runs on Apple chips. The Mac reaches it with the `jax-pc` command (a private SSH tunnel to 127.0.0.1:8341).
- Jax plan (docs/jax): the assistant on the closet PC, reached from anywhere through the VPS behind Google sign-in, with a diagram. A plan only; it waits on Drey's yes.

### Fixed
- The server and brain now start on Windows. Four Unix-only spots blocked it: a date limit in the usage scanner, the stack-dump signal, splitting the Claude path with shell rules (which ate the backslashes), and the tool token's Unix-only file calls. On Windows the brain runs the real claude.exe, because npm's claude.cmd goes through cmd.exe's 8,191-character limit.
- 93 brain and build tests had been failing because the repo path has a space ("My Apps"); the fake Claude path is quoted now.
- Dashboard: the run drawer is a right-hand drawer again (a style rule had dropped it into the page at the left), opaque, below the sticky header, and full width on phones. A failed load offers Try again and Close, and Escape works in every state.
- Dashboard: tab badges no longer push the tabs around while counts load, and each badge says what it counts. Only Specs, which waits on Drey, is filled.
- Dashboard: run times show a date when not from today, so "Last 24 hours: 0" no longer looks wrong next to yesterday's runs.

### Changed
- Dashboard: the summary sentence is the headline, with one "Review them" button for waiting specs. The plan percentage is the biggest number in the header. The open tab stays in the address after a reload, and the drawer opens with plain facts ("Took 43m 19s", cost in cents), with tokens, model and session folded under "Technical details".

## [2026-11-19]
### Changed
- Dashboard header and tabs in the orb look: a plain "Dashboard" title, sentence case, no scan lines, grid, corner brackets or numbered tabs. "Plan use" replaces "Subscription", the header counts say "Last 24 hours" because that is what they count, and phones hide them since the summary sentence covers it.

### Fixed
- Texts are wrapped as outside text, one line per message, and reading them is refused on a turn that already read a page or file. A staged text sends only when Drey's very next words are a yes (a "no, wait" or an unrelated question no longer releases it).

### Added
- `kill -USR1 <pid>` prints every thread's stack to the server log, to see what a busy server is doing without admin rights.

## [2026-11-18] (evening)
### Added
- Texts: Dreyvis reads your iMessages and sends one only after reading it back and hearing a yes on a later turn. The two-step rule lives in messages_bridge.py, not in the prompt, so a text it read can't send one.
- Dreyvis finds projects in ~/My Apps as well as the Desktop.
- The persona now tries Composio for calendar and mail before saying it isn't connected.

### Changed
- Connectors page matches the orb: #050508, one sky blue, system font, a field of blue dots.
- Connectors shows each app's real logo (initials only as a fallback), lists every app that needs signing in again at once instead of in a sideways row, and uses "Sign in again" everywhere for that one action.
- Connector errors are plain sentences that stay on the card or in the restart banner instead of a toast that vanished.
- Dashboard opens with one sentence on how today went, including specs waiting for review. On phones, run rows keep the project and reason, tabs wrap instead of hiding, and tapping a run scrolls to its details.
- Dashboard speaks plainly: each run shows its project name and a short reason ("Stopped because Dreyvis restarted mid-build") instead of the raw build prompt. "Needs attention" became "Needs you" and only lists failures from the last 3 days that weren't redone later.
- The voice and ears helpers show up as dreyvis-voice and dreyvis-ears in Activity Monitor.

### Fixed
- First spoken reply took 23s on average (80s worst) because the voice model loaded on the first sentence and often timed out. It now loads at startup; each sentence takes 0.3 to 0.9s.

## [2026-11-18]
### Added
- Dreyvis.app (Electron 45): its own window, menu-bar on/off switch, Option+Space mic mute, open at login. Replaces using a browser tab.
- Local ears: Whisper on Apple Silicon behind `/api/transcribe`, because Electron's built-in speech recognition refuses to run.
- `ask_model` tool: Dreyvis can hand a question to Codex, Grok or DeepSeek.
- Standalone orb demo at dreydrey9000.github.io/dreyvis/orb, also saved in Drey Design.
- Background service `com.drey.dreyvis`, so the server starts at login and restarts if it crashes.

- Composio bridge (composio_search, composio_execute): Gmail and 1,000+ apps; execute is an acting tool and its results count as outside text.
- 1BB connected through connections.json.
- Connectors page (`/connectors`, Cmd+3, a button on the orb): 40 recommended apps plus search over all 1,000 Composio apps, with one-click sign-in links that update on their own. Built so adding an app no longer needs a terminal.
- Connectors page redesign (Shelves layout on Aurora Glass, picked from a six-option board in docs/theme-board): a row per group (sign in again first, then connected, popular and Claude Code), unique app badges, its own remove dialog, and a pause button for the background motion.
- Import from Claude Code: one click copies a connector from ~/.claude.json. Utopia, Omi, Firecrawl and Zernio were added this way.
- Saving or removing a custom connector no longer restarts the brain; the page asks first, so you don't lose the current chat by surprise.
- Connector statuses answer from a cache and refresh in the background, so the page opens in about 0.06s instead of 3 to 46s.
- Custom connectors: add any remote MCP server by address and optional key. It's saved 0600 in connections.json, the key never goes back to the page, and the brain restarts on its own (builds are separate processes, so they keep running).
- Dashboard opens inside the app: a button on the orb, Cmd+1 / Cmd+2, and the menu-bar item.
- Animated orb GIF in the README.

### Fixed
- Grok runs inside a macOS sandbox (grok.sb): its CLI can run commands and its tool flags don't stop that, so an injected question could have made it act on the Mac.
- Codex, Grok and DeepSeek calls get a minimal environment instead of all of Dreyvis's settings.

### Changed
- Renamed to Dreyvis: app, window, persona, process name.
- The settings panel no longer asks for a Fish Audio key when the local voice is on.

## [2026-11-16]
### Added
- Local Kokoro voice instead of paid Fish Audio, switched on with `JARVIS_TTS=kokoro`.
- `start.sh` to run the server under a real process name.
