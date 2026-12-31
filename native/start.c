// Gets the window ready while the document is still being read. The work is the toolkit's.
#include <stdint.h>

void ui_gpu_warm(void);
void ui_gpu_settle(void);
void ui_linux_backdrop(uint32_t top, uint32_t rest, uint32_t height);

uint32_t redline_warm(void) { ui_gpu_warm(); return 0; }
uint32_t redline_settle(void) { ui_gpu_settle(); return 0; }
uint32_t redline_backdrop(uint32_t top, uint32_t rest, uint32_t height) { ui_linux_backdrop(top, rest, height); return 0; }
