// Which screens there are, and a window that fills a chosen one: for shows of slides with the notes
// on another screen. A screen is known by its number in the registry, the same on every connection.
// Included by shell_linux.c.

static bool on_wayland(const LinuxShell *s) { return s && !s->dead && s->kind == UI_SURFACE_WAYLAND && s->wl_dpy; }

// The number of screen `i`, or 0 past the last.
uint32_t redline_screen(uint64_t host, uint32_t i) {
    BORROW_SHELL(s, host);
    if (!on_wayland(s)) return 0u;
    for (uint32_t k = 0u; k < s->out_n; k++) if (s->wl_out[k] && i-- == 0u) return s->out_name[k];
    return 0u;
}

// The screen a window is on, or 0.
uint32_t redline_screen_of(uint64_t host) {
    BORROW_SHELL(s, host);
    return on_wayland(s) && s->has_active_out && s->active_out < s->out_n ? s->out_name[s->active_out] : 0u;
}

// The next window to open fills this screen from the start; 0 opens it as usual.
uint32_t redline_open_on(uint32_t screen) { g_open_on = screen; return 1u; }

// Lets a window fill a screen, 0 for the one it is on, or with `on` 0 makes it a window again.
uint32_t redline_fill(uint64_t host, uint32_t screen, uint32_t on) {
    BORROW_SHELL(s, host);
    if (!s || s->dead) return 0u;
    if (!on_wayland(s) || !s->xdg_top) return s->fullscreen == (on != 0u) ? 1u : (uint32_t)toggle_fullscreen(s);
    struct wl_output *out = NULL;
    for (uint32_t k = 0u; screen && k < s->out_n; k++) if (s->wl_out[k] && s->out_name[k] == screen) out = s->wl_out[k];
    s->fullscreen = on != 0u;
    // Some desktops leave a window that already fills a screen where it is.
    if (on && out && s->acked_full) xdg_toplevel_unset_fullscreen(s->xdg_top);
    if (on) xdg_toplevel_set_fullscreen(s->xdg_top, out);
    else xdg_toplevel_unset_fullscreen(s->xdg_top);
    (void)wl_display_flush(s->wl_dpy);
    return 1u;
}

uint32_t redline_filled(uint64_t host) {
    BORROW_SHELL(s, host);
    return s && s->fullscreen ? 1u : 0u;
}

// Hides the pointer over a window while it lies still, or shows it again.
uint32_t redline_hide_pointer(uint64_t host, uint32_t on) {
    BORROW_SHELL(s, host);
    if (!on_wayland(s)) return 0u;
    if (s->no_pointer == (on != 0u)) return 1u;
    s->no_pointer = on != 0u;
    if (s->ptr_inside) (void)apply_cursor_of(s);
    return 1u;
}

// The parts of the idle-inhibit protocol used here.
static const struct wl_interface idle_one_i;
static const struct wl_interface *idle_types[] = { &idle_one_i, &wl_surface_interface };
static const struct wl_interface *idle_none[] = { NULL };
static const struct wl_message idle_all_r[] = { { "destroy", "", idle_none }, { "create_inhibitor", "no", idle_types } };
static const struct wl_message idle_one_r[] = { { "destroy", "", idle_none } };
static const struct wl_interface idle_all_i = { "zwp_idle_inhibit_manager_v1", 1, 2, idle_all_r, 0, NULL };
static const struct wl_interface idle_one_i = { "zwp_idle_inhibitor_v1", 1, 1, idle_one_r, 0, NULL };
static struct wl_proxy *g_idle_all, *g_idle_one;

static void idle_global(void *d, struct wl_registry *r, uint32_t name, const char *kind, uint32_t v) {
    (void)d; (void)v;
    if (!g_idle_all && strcmp(kind, idle_all_i.name) == 0) g_idle_all = wl_registry_bind(r, name, &idle_all_i, 1);
}
static void idle_gone(void *d, struct wl_registry *r, uint32_t name) { (void)d; (void)r; (void)name; }
static const struct wl_registry_listener idle_l = { .global = idle_global, .global_remove = idle_gone };

// Keeps the screens from going dark while a window is there, or lets them again.
uint32_t redline_awake(uint64_t host, uint32_t on) {
    BORROW_SHELL(s, host);
    if (!on_wayland(s)) return 0u;
    if (!on) {
        if (g_idle_one) wl_proxy_marshal_flags(g_idle_one, 0, NULL, 1, WL_MARSHAL_FLAG_DESTROY);
        if (g_idle_all) wl_proxy_marshal_flags(g_idle_all, 0, NULL, 1, WL_MARSHAL_FLAG_DESTROY);
        g_idle_one = g_idle_all = NULL;
        (void)wl_display_flush(s->wl_dpy);
        return 1u;
    }
    if (g_idle_one || !s->wl_surf) return 1u;
    struct wl_event_queue *q = wl_display_create_queue(s->wl_dpy);
    struct wl_display *w = q ? wl_proxy_create_wrapper(s->wl_dpy) : NULL;
    if (w) {
        wl_proxy_set_queue((struct wl_proxy *)w, q);
        struct wl_registry *r = wl_display_get_registry(w);
        wl_proxy_wrapper_destroy(w);
        if (r) {
            wl_registry_add_listener(r, &idle_l, NULL);
            (void)wl_display_roundtrip_queue(s->wl_dpy, q);
            wl_registry_destroy(r);
        }
        if (g_idle_all) {
            // Neither ever has anything to say, so they can do without the queue.
            wl_proxy_set_queue(g_idle_all, NULL);
            g_idle_one = wl_proxy_marshal_flags(g_idle_all, 1, &idle_one_i, 1, 0, NULL, s->wl_surf);
            (void)wl_display_flush(s->wl_dpy);
        }
    }
    if (q) wl_event_queue_destroy(q);
    return g_idle_one != NULL;
}
