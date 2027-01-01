# v9 — complete texts

Same file format as `v8/`; a hadith may also carry `"p"`: the compiler's own words under the chapter title.

What changed against v8, after comparing every hadith word by word with a printed edition and two or three independent copies:

- **Muslim**: each number now holds all its routes (v8 kept only the last one).
- **Cut texts**: hadiths that stopped at the letters «باب» or «كتاب», often in the middle of a word, are complete again.
- **Glued texts**: chapter headings, editor's lines and the next hadith were removed from the ends of others.
- **Wrong numbers**: 32 numbers that repeated another hadith now carry their own.
- **Added**: 11 numbers in Muslim, 99 in al-Darimi, 183 in al-Mishkat, 13 in al-Shamail, and missing routes in al-Bukhari and al-Tirmidhi.
- Damaged characters repaired.

Known gap: the long introduction (muqaddima) of Sahih Muslim is not included in full.

Check: `python3 tools/v9/verify_v9.py v9`. Build and comparison scripts: `tools/v9/`.
