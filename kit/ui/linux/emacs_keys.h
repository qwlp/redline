// Emacs keys, below everything that has the keyboard. Over the pages the program reads them itself
// and only needs them unchanged; a text field or a list gets the plain keys that do the same.
// Included by shell_linux.c.

enum { KEYS_USUAL = 0, KEYS_PAGES = 1, KEYS_FIELD = 2, KEYS_CHORD = 3 };
static uint32_t g_keys_mode;
static bool g_keys_mark;     // moving selects, after Ctrl+Space
static uint32_t g_keys_held; // the first key of a chord: 'x', 'c' or 'h'

uint32_t redline_keys(uint32_t mode) {
    if (mode != g_keys_mode) { g_keys_mark = false; g_keys_held = 0; }
    g_keys_mode = mode;
    return mode;
}

// The Latin letter on a key, for shortcuts typed while another script is on: from another layout
// of the keyboard if there is one, else as on a US keyboard. 0 if the key has none.
static uint32_t latin_key(LinuxShell *s, uint32_t key, bool shift) {
    struct xkb_keymap *map = xkb_state_get_keymap(s->xkb_st);
    xkb_layout_index_t n = map ? xkb_keymap_num_layouts_for_key(map, key) : 0;
    for (xkb_layout_index_t i = 0; i < n; i++) {
        const xkb_keysym_t *syms = NULL;
        if (xkb_keymap_key_get_syms_by_level(map, key, i, 0, &syms) != 1) continue;
        uint32_t plain = xkb_keysym_to_utf32(syms[0]);
        if (plain <= 32u || plain >= 127u) continue;
        if (!shift) return plain;
        if (xkb_keymap_key_get_syms_by_level(map, key, i, 1, &syms) == 1) {
            uint32_t up = xkb_keysym_to_utf32(syms[0]);
            if (up > 32u && up < 127u) return up;
        }
        return plain;
    }
    static const char low[] = "1234567890-=\0\0qwertyuiop[]\0\0asdfghjkl;'`\0\\zxcvbnm,./";
    static const char high[] = "!@#$%^&*()_+\0\0QWERTYUIOP{}\0\0ASDFGHJKL:\"~\0|ZXCVBNM<>?";
    return key >= 10u && key - 10u < sizeof(low) - 1u ? (uint32_t)(uint8_t)(shift ? high : low)[key - 10u] : 0u;
}

static void field_send(LinuxShell *s, int32_t key, uint32_t mods, uint64_t ts) {
    push(s, (HostEvent){ .kind = EV_KEY, .mods = mods, .a = key, .t_ns = ts });
}

// Gives a field or a list the plain keys for an Emacs one. True when the key is dealt with. `ch` is
// the character with Shift applied and `named` the key's code if it has one.
static bool field_key(LinuxShell *s, uint32_t ch, int32_t named, uint32_t mods, uint32_t again, uint64_t ts) {
    enum { UP = 0xF700, DOWN = 0xF701, LEFT = 0xF702, RIGHT = 0xF703, HOME = 0xF729, END = 0xF72B, PGUP = 0xF72C, PGDN = 0xF72D, DEL = 0xF728 };
    bool ctrl = (mods & MOD_PRIMARY) != 0, alt = (mods & MOD_ALT) != 0;
    if ((mods & MOD_SUPER) != 0) return false;
    if (ch >= 'A' && ch <= 'Z') ch += 32u;
    uint32_t held = g_keys_held, pull = (mods & MOD_SHIFT) | (g_keys_mark ? MOD_SHIFT : 0u);
    g_keys_held = 0;
    if (held) {
        if (held == 'x' && !ctrl && ch == 'h') field_send(s, 'a', MOD_PRIMARY, ts);
        else if (held == 'x' && !ctrl && ch == 'u') field_send(s, 'z', MOD_PRIMARY, ts);
        return true;
    }
    if (named != 0 && named != 32) {
        bool moves = named == UP || named == DOWN || named == LEFT || named == RIGHT || named == HOME || named == END;
        if (alt && named == 127) {
            field_send(s, LEFT, MOD_PRIMARY | MOD_SHIFT, ts);
            field_send(s, 'x', MOD_PRIMARY, ts);
            g_keys_mark = false;
            return true;
        }
        if (moves && g_keys_mark) { field_send(s, named, mods | MOD_SHIFT | again, ts); return true; }
        if (!moves) g_keys_mark = false;
        return false;
    }
    if (ctrl == alt) { if (!ctrl) g_keys_mark = false; return false; }
    int32_t to = 0;
    uint32_t with = 0;
    if (ctrl) {
        switch (ch) {
            case 'a': to = HOME; with = pull; break;
            case 'e': to = END; with = pull; break;
            case 'b': to = LEFT; with = pull; break;
            case 'f': to = RIGHT; with = pull; break;
            case 'n': case 's': to = DOWN; break;
            case 'p': case 'r': to = UP; break;
            case 'v': to = PGDN; break;
            case 'd': to = DEL; break;
            case 'm': case 'j': to = 13; break;
            case 'i': to = 9; break;
            case 'y': to = 'v'; with = MOD_PRIMARY; break;
            case 'w': to = 'x'; with = MOD_PRIMARY; break;
            case '/': case '_': case '-': case 'z': to = 'z'; with = MOD_PRIMARY; break;
            case '?': to = 'z'; with = MOD_PRIMARY | MOD_SHIFT; break;
            case 'k': field_send(s, END, MOD_SHIFT, ts); to = 'x'; with = MOD_PRIMARY; break;
            case ' ': case '@': case '2': g_keys_mark = !g_keys_mark; return true;
            case 'g':
                if (g_keys_mark) { g_keys_mark = false; field_send(s, RIGHT, 0, ts); return true; }
                to = 27; break;
            case 'x': case 'c': case 'h': g_keys_held = ch; return true;
            default: return ch >= 'a' && ch <= 'z';
        }
        if (ch != 'a' && ch != 'e' && ch != 'b' && ch != 'f') g_keys_mark = false;
    } else {
        switch (ch) {
            case 'f': to = RIGHT; with = MOD_PRIMARY | pull; break;
            case 'b': to = LEFT; with = MOD_PRIMARY | pull; break;
            case '<': to = HOME; with = pull & (g_keys_mark ? MOD_SHIFT : 0u); break;
            case '>': to = END; with = pull & (g_keys_mark ? MOD_SHIFT : 0u); break;
            case 'n': to = DOWN; break;
            case 'p': to = UP; break;
            case 'v': to = PGUP; break;
            case 'w': to = 'c'; with = MOD_PRIMARY; break;
            case 'd': field_send(s, RIGHT, MOD_PRIMARY | MOD_SHIFT, ts); to = 'x'; with = MOD_PRIMARY; break;
            case '_': to = 'z'; with = MOD_PRIMARY | MOD_SHIFT; break;
            default: return true;
        }
        if (ch != 'f' && ch != 'b' && ch != '<' && ch != '>') g_keys_mark = false;
    }
    field_send(s, to, with | again, ts);
    return true;
}
