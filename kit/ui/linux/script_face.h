// Fonts for writing the interface's own font lacks, such as Khmer or Thai. Drawing and measuring both
// go by this, so that what is measured is what is drawn. Include after Fontconfig, FreeType and
// ui_ime.h.
#ifndef UI_SCRIPT_FACE_H
#define UI_SCRIPT_FACE_H

#define SCRIPT_FACES    12u
#define SCRIPT_PATH_CAP 1024u

typedef struct {
    char     path[SCRIPT_PATH_CAP];
    int      index;
    uint32_t block;
    bool     tried, set;
} ScriptFace;

// The part of Unicode a letter is looked up under, or 0 for what is not a letter of a script: signs,
// arrows and pictures come from the usual fallback face one by one.
static inline uint32_t script_block(uint32_t c) {
    if (c < 0x0590u || (c >= 0x1D00u && c < 0x2C00u) || (c >= 0xE000u && c < 0xF900u) || (c >= 0xFE00u && c < 0xFE10u) || c >= 0x1D000u) return 0u;
    // Chinese and Japanese share a font.
    if ((c >= 0x2E80u && c < 0xA000u) || (c >= 0xF900u && c < 0xFB00u) || (c >= 0xFF00u && c < 0xFFF0u)) return 0x2E80u >> 7;
    if (c >= 0xAC00u && c < 0xD7B0u) return 0xAC00u >> 7;
    return c >> 7;
}

static inline uint32_t script_step(uint8_t lead) { return lead < 0x80u ? 1u : (lead < 0xE0u ? 2u : (lead < 0xF0u ? 3u : 4u)); }

// The first letter of a text that 'main' has no glyph for, or 0.
static inline uint32_t script_missing(FT_Face main, const uint8_t *s, uint32_t len) {
    for (uint32_t i = 0; i < len; i += script_step(s[i])) {
        if (s[i] < 0xD6u) continue;
        uint32_t c = ui_utf8_scalar_at(s, len, i);
        if (script_block(c) != 0u && FT_Get_Char_Index(main, c) == 0) return c;
    }
    return 0u;
}

// Which of 'faces' has the letter, asking Fontconfig the first time; SCRIPT_FACES if none does.
static inline uint32_t script_find(ScriptFace *faces, uint32_t c) {
    uint32_t block = script_block(c);
    uint32_t ix = 0;
    while (ix < SCRIPT_FACES && faces[ix].tried && faces[ix].block != block) ix++;
    if (ix == SCRIPT_FACES) return SCRIPT_FACES;
    ScriptFace *f = &faces[ix];
    if (f->tried) return f->set ? ix : SCRIPT_FACES;
    f->tried = true;
    f->block = block;
    FcPattern *pat = FcPatternCreate();
    FcCharSet *has = FcCharSetCreate();
    if (pat && has) {
        FcCharSetAddChar(has, c);
        FcPatternAddCharSet(pat, FC_CHARSET, has);
        FcPatternAddString(pat, FC_FAMILY, (const FcChar8 *)"sans-serif");
        FcPatternAddBool(pat, FC_SCALABLE, FcTrue);
        FcConfigSubstitute(NULL, pat, FcMatchPattern);
        FcDefaultSubstitute(pat);
        FcResult res = FcResultNoMatch;
        FcFontSet *all = FcFontSort(NULL, pat, FcTrue, NULL, &res);
        for (int i = 0; all && i < all->nfont && !f->set; i++) {
            FcCharSet *got = NULL;
            FcChar8 *file = NULL;
            FcBool grows = FcFalse;
            if (FcPatternGetCharSet(all->fonts[i], FC_CHARSET, 0, &got) != FcResultMatch || !FcCharSetHasChar(got, c)) continue;
            if (FcPatternGetBool(all->fonts[i], FC_SCALABLE, 0, &grows) == FcResultMatch && !grows) continue;
            if (FcPatternGetString(all->fonts[i], FC_FILE, 0, &file) != FcResultMatch || !file || strlen((const char *)file) >= SCRIPT_PATH_CAP) continue;
            if (FcPatternGetInteger(all->fonts[i], FC_INDEX, 0, &f->index) != FcResultMatch) f->index = 0;
            snprintf(f->path, sizeof(f->path), "%s", (const char *)file);
            f->set = true;
        }
        if (all) FcFontSetDestroy(all);
    }
    if (has) FcCharSetDestroy(has);
    if (pat) FcPatternDestroy(pat);
    return f->set ? ix : SCRIPT_FACES;
}

// Where the stretch from 'at' that one face draws ends, and whether that is 'other' rather than 'main'.
static inline uint32_t script_stretch(FT_Face main, FT_Face other, const uint8_t *s, uint32_t len, uint32_t at, bool *in_other) {
    int now = -1;
    uint32_t i = at;
    while (i < len) {
        uint32_t c = ui_utf8_scalar_at(s, len, i);
        // Joiners and break marks stay with the letters around them.
        if (c < 0x200Bu || c > 0x200Fu) {
            int want = script_block(c) != 0u && FT_Get_Char_Index(main, c) == 0 && FT_Get_Char_Index(other, c) != 0;
            if (now >= 0 && want != now) break;
            now = want;
        }
        i += script_step(s[i]);
    }
    *in_other = now == 1;
    return i < len ? i : len;
}

#endif
