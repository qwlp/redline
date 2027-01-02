// Gets the window ready while the document is still being read. The work is the toolkit's.
#include <malloc.h>
#include <stdint.h>

void ui_gpu_warm(void);
void ui_gpu_settle(void);
void ui_linux_backdrop(uint32_t top, uint32_t rest, uint32_t height);
uint64_t ui_linux_take_dropped(uint8_t *out, uint64_t cap);

uint32_t redline_warm(void) { ui_gpu_warm(); return 0; }
uint32_t redline_settle(void) { ui_gpu_settle(); return 0; }
uint32_t redline_backdrop(uint32_t top, uint32_t rest, uint32_t height) { ui_linux_backdrop(top, rest, height); return 0; }
uint64_t redline_dropped(uint8_t *out, uint64_t cap) { return ui_linux_take_dropped(out, cap); }

// Reading a big file takes several times the memory of what comes of it. This gives the rest back.
uint32_t redline_give_back(void) { return (uint32_t)malloc_trim(0); }
