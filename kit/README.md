# kit/ui

A copy of Blood's window toolkit, `pkg/ui` of https://github.com/anomalyco/blood at v0.0.25
(commit 427981f4d5a53da52eaa1f70b75170bd23c2de46), under the MIT licence in `ui/LICENSE`.

Taken out: its tests, examples and the parts for Windows, Android, iOS, the web and terminals.

Changed: `linux/wgpu_linux.c`, `linux/shaders.wgsl.inc` and the new `linux/blur.wgsl.inc` draw
`Style.frost` on Linux, which the toolkit has only on macOS. When a frame has a frosted box, what
lies under the overlay layer is drawn into a texture first, made smaller and blurred, and frosted
boxes show it behind their own color.

Scrolling and scale on Linux, in `linux/wayland_linux.c`, `linux/shell_linux.*` and the protocols in
`linux/third_party`: fingers on a touchpad scroll both ways, exactly as far as they go, and the pages
roll on once they are lifted; a pinch is told as a scroll with Ctrl. Windows are drawn in the screen's
own pixels at any scale, such as 1.25 or 1.5. `InputKind.Wheel` says with `momentum` that a scroll only
rolls on, and lists don't scroll while Ctrl is held. On X11 the wheel also goes sideways.
