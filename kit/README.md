# kit/ui

A copy of Blood's window toolkit, `pkg/ui` of https://github.com/anomalyco/blood at v0.0.25
(commit 427981f4d5a53da52eaa1f70b75170bd23c2de46), under the MIT licence in `ui/LICENSE`.

Taken out: its tests, examples and the parts for Windows, Android, iOS, the web and terminals.

Changed: `linux/wgpu_linux.c`, `linux/shaders.wgsl.inc` and the new `linux/blur.wgsl.inc` draw
`Style.frost` on Linux, which the toolkit has only on macOS. When a frame has a frosted box, what
lies under the overlay layer is drawn into a texture first, made smaller and blurred, and frosted
boxes show it behind their own color.
