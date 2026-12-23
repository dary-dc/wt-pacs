// The C calls of lab/app-painter/src/lib.rs; every string returned is JSON, freed by app_painter_free.
#include <stdbool.h>
#include <stdint.h>

typedef struct App App;

App *app_painter_open(void *layer, uint32_t width, uint32_t height, double scale, const char *url, const char *cert,
                      const char *metadata, char **error);
char *app_painter_show(App *app, uint32_t index);
char *app_painter_state(App *app);
bool app_painter_save(App *app, const char *path);
void app_painter_free(char *s);
