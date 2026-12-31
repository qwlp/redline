// Pointer shapes the toolkit has no name for: diagonal, move, grab, crosshair. A second wl_pointer
// on the window's own connection learns the serial the compositor wants with each shape.
#define _GNU_SOURCE
#include <dlfcn.h>
#include <stdint.h>
#include <string.h>
#include <wayland-client.h>

static struct wl_display *dpy;
static struct wl_event_queue *queue;
static struct wl_registry *registry;
static struct wl_seat *seat;
static struct wl_pointer *mouse;
static struct wl_proxy *manager, *device;
static uint32_t serial, inside;

// The program's own definition is found before the library's, which it calls.
struct wl_display *wl_display_connect(const char *name) {
    struct wl_display *(*real)(const char *) = (struct wl_display * (*)(const char *)) dlsym(RTLD_NEXT, "wl_display_connect");
    struct wl_display *d = real ? real(name) : NULL;
    if (!dpy) dpy = d;
    return d;
}

// The parts of the cursor-shape protocol used here: get_pointer (request 1) and set_shape (request 1).
static const struct wl_interface device_i;
static const struct wl_interface *get_types[] = { &device_i, &wl_pointer_interface };
static const struct wl_interface *none[] = { NULL, NULL };
static const struct wl_message manager_r[] = { { "destroy", "", none }, { "get_pointer", "no", get_types }, { "get_tablet_tool_v2", "no", none } };
static const struct wl_message device_r[] = { { "destroy", "", none }, { "set_shape", "uu", none } };
static const struct wl_interface manager_i = { "wp_cursor_shape_manager_v1", 1, 3, manager_r, 0, NULL };
static const struct wl_interface device_i = { "wp_cursor_shape_device_v1", 1, 2, device_r, 0, NULL };

static void enter(void *d, struct wl_pointer *p, uint32_t s, struct wl_surface *f, wl_fixed_t x, wl_fixed_t y) { (void)d; (void)p; (void)f; (void)x; (void)y; serial = s; inside = 1; }
static void leave(void *d, struct wl_pointer *p, uint32_t s, struct wl_surface *f) { (void)d; (void)p; (void)s; (void)f; inside = 0; }
static void motion(void *d, struct wl_pointer *p, uint32_t t, wl_fixed_t x, wl_fixed_t y) { (void)d; (void)p; (void)t; (void)x; (void)y; }
static void button(void *d, struct wl_pointer *p, uint32_t s, uint32_t t, uint32_t b, uint32_t v) { (void)d; (void)p; (void)s; (void)t; (void)b; (void)v; }
static void axis(void *d, struct wl_pointer *p, uint32_t t, uint32_t a, wl_fixed_t v) { (void)d; (void)p; (void)t; (void)a; (void)v; }
// Bound at version 1, so nothing newer is ever sent.
static const struct wl_pointer_listener mouse_l = { .enter = enter, .leave = leave, .motion = motion, .button = button, .axis = axis };

static void caps(void *d, struct wl_seat *s, uint32_t c) {
    (void)d;
    if ((c & WL_SEAT_CAPABILITY_POINTER) && !mouse) { mouse = wl_seat_get_pointer(s); if (mouse) wl_pointer_add_listener(mouse, &mouse_l, NULL); }
    if (!(c & WL_SEAT_CAPABILITY_POINTER) && mouse) {
        if (device) { wl_proxy_marshal_flags(device, 0, NULL, 1, WL_MARSHAL_FLAG_DESTROY); device = NULL; }
        wl_pointer_destroy(mouse); mouse = NULL; inside = 0;
    }
}
static const struct wl_seat_listener seat_l = { .capabilities = caps };

static void global(void *d, struct wl_registry *r, uint32_t name, const char *kind, uint32_t v) {
    (void)d; (void)v;
    if (!strcmp(kind, "wl_seat") && !seat) { seat = wl_registry_bind(r, name, &wl_seat_interface, 1); if (seat) wl_seat_add_listener(seat, &seat_l, NULL); }
    if (!strcmp(kind, manager_i.name) && !manager) manager = wl_registry_bind(r, name, &manager_i, 1);
}
static void gone(void *d, struct wl_registry *r, uint32_t name) { (void)d; (void)r; (void)name; }
static const struct wl_registry_listener registry_l = { .global = global, .global_remove = gone };

// The connection goes when its window does, also one that couldn't open: nothing made on it may be used after.
void wl_display_disconnect(struct wl_display *d) {
    void (*real)(struct wl_display *) = (void (*)(struct wl_display *)) dlsym(RTLD_NEXT, "wl_display_disconnect");
    if (d && d == dpy) {
        if (device) wl_proxy_destroy(device);
        if (manager) wl_proxy_destroy(manager);
        if (mouse) wl_pointer_destroy(mouse);
        if (seat) wl_seat_destroy(seat);
        if (registry) wl_registry_destroy(registry);
        if (queue) wl_event_queue_destroy(queue);
        device = manager = NULL; mouse = NULL; seat = NULL; registry = NULL; queue = NULL; dpy = NULL;
        serial = inside = 0;
    }
    if (real) real(d);
}

// Takes what the window's loop has read for us; never waits. `shape` 0 only does that, any other
// is a number of the protocol. Returns 1 if the shape was asked for.
uint32_t redline_pointer(uint32_t shape) {
    if (!dpy || wl_display_get_error(dpy)) return 0;
    if (!queue) {
        queue = wl_display_create_queue(dpy);
        if (!queue) return 0;
        struct wl_display *w = wl_proxy_create_wrapper(dpy);
        if (!w) return 0;
        wl_proxy_set_queue((struct wl_proxy *)w, queue);
        registry = wl_display_get_registry(w);
        wl_proxy_wrapper_destroy(w);
        if (registry) wl_registry_add_listener(registry, &registry_l, NULL);
    }
    if (wl_display_dispatch_queue_pending(dpy, queue) < 0) return 0;
    uint32_t done = 0;
    if (shape && inside && manager && mouse) {
        if (!device) device = wl_proxy_marshal_flags(manager, 1, &device_i, 1, 0, NULL, mouse);
        if (device) { wl_proxy_marshal_flags(device, 1, NULL, 1, 0, serial, shape); done = 1; }
    }
    wl_display_flush(dpy);
    return done;
}
