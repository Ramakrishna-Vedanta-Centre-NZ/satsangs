# Festival films

Scripts that made the Nama Sankirtana sing-along films of 1 January 2027 (audio, verses in Devanagari and transliteration, changing pictures).

- `text.py`: the verses and the conversion to Devanagari. `grid.py`: line order and the start time of each sung line. `build.py`: screens, pictures, captions, film. `ver.py`: checks each sung line against the text.
- Paths point to the working folder of the session that made them; change them before reuse.
- To move one line, edit its time after `track(...)` in `build.py` and render again.
- Text note: the Centre's slides lack the line after no. 19, "jaganmātṛ-darśanāya roruvan hi Rāmakṛṣṇa". Confirmed on 1 January 2027 from vivekavani.com and vedantazurich.ch, and corrected in the film. Both films were compared with the texts on vivekavani.com.
- `patch.py`: replaces one screen without rendering the whole film again.
- Opening and closing music: an instrumental piece supplied by Swamiji (Shanno Mitra), added very softly in place of the generated tanpura sound in `build.py`. Only the sound was replaced; the picture was not rendered again.
