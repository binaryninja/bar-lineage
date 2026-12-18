## Verdict: CHANGES_REQUESTED

## Blocking Issues

1. **The locked sync table misplaces the emotional payoff.** `runs/multi-agent-workflows/script-v1/outputs/draft.md:621–632,659–686` — The candle extinguishes at 2:51.8 in S47, but its specified frame 4144 is 20 frames late. The laugh and coda likewise land 20 frames late, in S48. Following the frame table would leave the candle burning after the blow and separate the child's reaction from the intended musical entrance.

   Use the shot timecodes as authoritative. Calculate instantaneous events using `round(seconds × 24) + 1` for one-based Blender frames. Preserve inclusive shot ranges.

   | Event | Time | Correct frame |
   |---|---|---:|
   | Blue bead / music stop | 1:15.0 | 1801 |
   | Piano answer | 1:33.9 | 2255 |
   | Blocked blow | 2:28.2 | 3558 |
   | Child's puzzled reaction | 2:30.2 | 3606 |
   | Flame out | 2:51.8 | 4124 |
   | Laugh / coda | 2:52.3 | 4136 |

   Keep frame 4320 as the final illuminated picture and cut at the 180.000-second boundary. Update S49 and the sync table accordingly.

2. **Several explicitly timed performances cannot fit their allotted windows.** `runs/multi-agent-workflows/script-v1/outputs/draft.md:8–9,287–299,392–398,505–521,629–631` — The shot-level averages pass, but the internal directions defeat the intended performances.

   - **S17:** Nine words require at least 3.91 seconds at the specified maximum rate. The 0.3-second reveal and 0.8-second hold leave 3.4 seconds. Remove Fable's “You've got cream…” and let the moustache and Astra's “Noted” deliver the joke.
   - **S27:** Astra's final nine words begin at 1:29.2, leaving 2.8 seconds before the cut. That requires 3.21 words/s during a deliberately hushed moment. Shorten her line to “It's us. We're making the wind.” Six words fit at 2.14 words/s.
   - **S37:** Six sequential calls on separate downbeats at 84 BPM in 3/4 span at least 10.71 seconds between their first and last onsets. They cannot finish within the prescribed seven seconds. Remove the repeated calls from S37 and restore the synthesis's uninterrupted, dialogue-free crossing. S34–S36 have already taught the pattern.
   - **S47:** “Make a wish” begins just 0.7 seconds before the inhale. Give Jeremy the line at 2:50.0, allow the inhale underneath its final word, and finish before the blow at 2:51.4. Start “Thank you” at 2:49.0.

   Recount the revised dialogue and remove the unsupported claim of 85 seconds without speech. At 258 words and a maximum of 2.3 words/s, the current draft allows at most 67.8 seconds without dialogue, assuming sequential delivery. The suggested cuts leave 244 words, within the current review brief.

3. **The crossing's physical choreography contradicts its own warning system.** `runs/multi-agent-workflows/script-v1/outputs/draft.md:33–35,48–65,472–487,505–520` — Fable's whistle gives the team 0.4 seconds before impact. S34 requires his subsequent call and a 0.9-second rotation to finish before the gust arrives. The central demonstration of cooperation therefore cannot play as written. S37 also places the tray alongside fan three at approximately 2:04, although the specified linear tray keys put that crossing at 2:08.25.

   Keep the established warning order. Start the rotation on the wrapper flutter, have Fable whistle and call during the movement, and establish the overlapping edge by the gust at +0.8 seconds. Let the remaining 0.1 seconds settle the formation. Maintain continuous coverage through subsequent rotations. Correct the fan pass to 2:08.25 and time the camera orbit and crown reveal against that position. Specify that the seven rotations alternate direction with the oscillating fan.

## Non-Blocking Suggestions

- **Timing audit passed at shot level.** `outputs/draft.md:700–755` — Independently recounted all 49 shots against their dialogue, excluding performance tags and the child's designated SFX. Every individual row matches. The shots tile 0:00.0–3:00.0 continuously, including all 4,320 frames.

  | Speaker | Recount |
  |---|---:|
  | Jeremy | 49 |
  | Neon | 80 |
  | Fable | 57 |
  | Astra | 72 |
  | **Total** | **258** |

  The average is 1.43 words/s, with a maximum shot average of 2.00 words/s. The current total is acceptable. There is no creative reason to pad the revision back to 250 words.

- **Protect the central story.** `outputs/draft.md:109–232,343–456,547–645` — The match wakes three recognizably different characters. The shared task is immediately legible. Their competing attempts cause the near-extinction, and each character contributes something indispensable to the recovery. The blocked birthday blow is an excellent second turn because their successful solution becomes the final obstacle. Jeremy's “That part's hers” earns his presence and gives the film a human purpose. Keep this structure.

- **The concept clears the prior-art test.** `notes/Fable-history.md:205–242` — The bright seaside sundae bar, hinged paper characters, moving physical objective and voluntary surrender of the flame are substantially fresher than all five previous films. The five spent matches are a discreet Easter egg. Keep them incidental. No additional references to earlier runs are needed.

- **Trust the audience during the ending.** `outputs/draft.md:581–645` — Fable's “Oh. It's a birthday candle” explains something viewers have understood since the opening. Let his gentle fold answer Jeremy instead. Preserve Neon's “But I just got good at this,” the strongest character line in the script. Consider dropping the final “Fair” so that Astra's sleepy “Not our part” lands before the music resolves.

- **Give the final image more reading time.** `outputs/draft.md:634–655` — The concluding board currently holds for only 0.8 seconds. Begin the smoke-following tilt during the final second of S48, settle on the board by 2:58.2, and hold through the resolving C. The delayed completion of the opening joke deserves a readable finish.

- **Reconcile the animation controls.** `outputs/draft.md:54–65,135–153,547–563` — Permit the scripted ignition overshoot of 1.15 and canopy overshoot of 85°. Set the child's inhale toward +X and the blow toward −X. Explicitly exempt the child's breaths from the fan-warning sequence, preserving the surprise at arrival. Give the wrapper an exposed position near the wick in macro shots so it remains readable when the coupe stem is outside the frame.

- **Keep production focused on the three difficult images.** `outputs/draft.md:67–82,385–400,505–521,607–632` — The hinged paper rigs, instanced fans, emissive flame, shadow cutouts and mesh smoke are feasible within the stated production constraints. The highest risks are the blue bead against daylight, the continuous rotating formation and Neon's final close. Test these in inexpensive animated previews before committing to the full render. Make a 49-shot contact sheet, with additional samples throughout S37. Use twos for ordinary coverage and prioritize ones for the fast flinch, rotations and extinction if the benchmark permits.

- **Use the existing cast lock.** `outputs/draft.md:15–25`, `notes/cast.md:5–11` — All three designed voices and Jeremy are already locked. Reference those IDs directly, retain the older voices only as fallbacks, and verify the revised whisper and handoff timings from the generated speech before animation. Neon's exuberance, Fable's attentive warmth and Astra's economical deadpan are distinct enough to carry the film without lip-sync.
